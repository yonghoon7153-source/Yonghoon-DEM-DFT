# 🔬 문헌 ↔ 우리 DEM+MPM — 차이 + 적용 인사이트

> 기준값: `our_dem_baseline.md`. 각 축마다 "문헌이 뭐라 하나 / 우리가 뭐라 하나 / 왜 다른가 / 어떻게 쓰나".
>
> ## ⭐필독 / 우리-랩 — **Jong-Won Lee 그룹(Hanyang) 자매 논문 2편** = 모델이 따라가야 할 실험 trend의 기준점.
> 두 논문은 **같은 NCA/NCM–LPSCl 계면의 두 렌즈** (Junhee Kang 공통저자):
> - **Kang & Shin 2025 (ACS AMI 17, 60558) = *역학/균열*.** 소재 NCA(Ni₀.₈₈)+LPSCl; bimodal 패킹 이득 ↔ **큰 입자
>   사이클 균열**(유지 47.7%/67.3%@100cyc); 균열 driver = **Li 농도·응력 구배(큰 입자 ~10×)**, 가압 아님; FEM =
>   **Voronoi 다결정 + cohesive-zone damage**; **E_NCA=175·E_LPSCl=22.1**. 축: A 패킹-균열 대가 / B EIS-TLM 열화
>   시그니처 / C FEM cohesive-zone ↔ 우리 MPM J2 / F 사이클 chemo-mechanics. digest `papers/kang2025_toughened_bimodal_nca_lzo.md`.
> - **Kim, Kang, Park, Lee 2025 (Electrochim. Acta 542, 147413) = *임피던스/반응속도*.** 소재 **NCM811(=우리
>   production)+LPSCl+SuperP** (62:37/72:27/82:17 wt%) + 할라이드 LZC; **modified TLM**(이온 z₁/전자 z₃ 두 레일 +
>   계면 z₂ crossrail)으로 **R_ion·R_ct·C_dl·고상확산(Warburg) *동시 분해*** = 우리 Kirchhoff/Holm σ-솔버의 실험
>   카운터파트 (단 우리는 z₁만 → R_ct·C_dl·확산·E_a 는 **우리 미보유**); **bulk σ LPSCl 1.6=Minnmann 1.6**·LZC
>   할라이드 0.51; **GB≈bulk**(우리 Cronau GB 인자 정당화); **uncoated R_ct=coated 의 ~20×**(=Kang 분해→균열의
>   *kinetics* 짝); T-스윕 **E_a 서열 R_ct≫GB>확산>bulk**. 축: B σ_ionic 3번째 TLM 앵커+GB / C 코팅 화학 패시베이션 /
>   D 할라이드 cross-check / **F R_ct·C_dl·E_a 미보유 새 축**. digest `papers/kim2025_impedance_decoupling_tlm_assb.md`,
>   CSV `docs/data/kim2025_tlm_kinetics_anchors.csv`.
> ★ **두 자매 논문의 연결:** 같은 황화물-계면 산화분해가 *역학*(균열, Kang)과 *kinetics*(R_ct↑ ~20×, Kim) 양쪽으로
> 나타나며, 우리 DEM+MPM 은 그 *구조→수송 σ* 를 채운다 → **structure-σ(우리) / mechanics(Kang) / kinetics(Kim) 3자 분업.**
> - ⭐ **2026-09-22 추가 — 세 번째 자매편 = Lee, Kim, Yang, Kim, Park, Lee 2026 (Energy Storage Mater. 86, 104985) = *급속충전 균열 · ⚠ 액체계 LIB*.**
>   NCM92 bimodal(LPC 12 µm 다결정 : SSC 3 µm 단결정 = 6:4) 의 3C 열화를 **입자-해상 3D 전기화학-역학 모델 + FIB-SEM** 으로
>   "분리막 쪽 LPC 균열"(면적분율 **3.4 vs 1.2 %**) 로 지목하고, **SSC-only 10 µm 상층 bilayer(BLE-10)** 로 LPC 표면응력 ~300 → <150 MPa,
>   유지율 **62.4 → 76.2 %**(3C·300 cyc). ⛔ **황화물 아님 — 값 전이 금지**, 자리 = **C**(입자 내부 응력장·z-분포) / **F**(층상 설계·f_broken(z)).
>   digest `papers/lee2026_microcrack_tolerant_bilayer_cathode_chemomech_fastcharging.md`. **Siwon Kim(Kim 2025 의 1저자)이 2저자** =
>   같은 그룹의 세 렌즈: 임피던스(Kim) · 역학/균열(Kang) · **급속충전 균열·층상 설계(Lee)**.
>
> 현재 digest: **⭐Kang&Shin2025(랩 자체논문, NCA+LPSCl)**, Varkey2026·So2021·Martin-Bouvard2003·Bouvard2000(압밀), Bazzoun2026(전달),
> **★★★Zunker&Kamrin 2024 I·II + 2025(MDR 접촉모델 3부작 — *우리 18× 연화의 가장 강한 반례 후보* + 층(2.75) 신설; §A·§C·§F · 2025 = 출판본 Powder Technol. 459, 120972 로 11-12 보강)**,
> McGeary1961(패킹), **Lee2025·Minnmann2021 JES·Doux2020·Cronau2021(실험 앵커 — 우리 NCM/LPSCl 소재계)**,
> **★ Bielefeld2019(우리와 가장 가까운 *구조-모델링 peer* — GeoDict stochastic-placement percolation, Janek 그룹)**,
> **★ Bielefeld2020(=2019의 *σ-추가 후속편*, 같은 1저자·GeoDict — flux-PDE 연속체 σ_eff,ion+τ²+바인더 영향; ⚠위시리스트 "2022"=오기, 실제 2020)**.
> elasto-plastic 종합 = `elasto_plastic_feasibility.md`. ★ **Minnmann 2021 JES = 우리 porosity/σ_ion/τ 앵커의
> 진짜 출처** (digest `docs/lit_minnmann2021_jes_charge_transport_bottlenecks.md`; 2022 Perspective 아님).
>
> ★ **Stack-pressure 3종 압력 구분 (Doux2020 + Cronau2021 + Minnmann2021):** **제조압(fab ~300–490 MPa)**
> = 압밀/porosity/Heckel(우리 300, Heckel P_y 138) ≠ **측정/작동압(stack ~5–70 MPa)** = 계면접촉/creep/σ-측정
> (Doux 5 MPa 최적 / Minnmann 측정 40 / Cronau sputter 5–10). Doux digest `docs/lit_doux2020_stack_pressure_assb.md`,
> Cronau `docs/lit_cronau2021_stack_pressure_ionic_conductivity.md`.
>
> ★ **Lee2025 (Nat. Commun. 2025, UCSD+LGES)** 는 유일하게 **우리와 완전히 같은 소재계**(LPSCl + NCM811/82 +
> **VGCF + PTFE** 둘 다)의 **순수 실험** 막 논문 → 시뮬 경쟁 아니라 **frame[4] 외부 실험 앵커**.  세 곳에 매핑:
> (B) PTFE% σ 페널티 + 조성별 σ 실측 = 우리 σ_e/σ_ionic·Stage-2 보정/검증; (C) binder-VGCF fibril망 = 우리 CBD
> morphology 모델 검증 + PC/SC-NCM 균열 = 우리 AM 파괴 검증.  데이터 `docs/data/lee2025_transport_anchors.csv`.
>
> ## 🎤 발표 덱 (papers/ 보다 한 등급 낮음 — `talks/README.md`)
> **[YMLee26-DTBL]** `talks/lee2026_yonsei_dtbl_ai_electrode_digitaltwin.md` — **이용민(연세대 DTBL),
> "AI를 활용한 전극 미세구조 디지털화 기술과 물리 기반 배터리 시뮬레이션"** (2026 Korean Battery Symposium,
> 8/21, 자료집 pp.259–278, 인쇄 슬 39장; 사용자 분류 `(미분류)`).  **우리 DEM+MPM 계보의 *상류 그룹이 스스로
> 그린 2026년 지도 + 자기 한계 목록***.  정본 4편은 이미 보유 — `papers/park2020_...`·`kim2024_...`·
> `lim2025_...`·`song2025_...` → **수치 인용은 논문에서, 덱은 지도로만.**
> - **✅ 재확인된 우리 positioning 2건**: ① 2026년 발표에서도 구조 *생성*은 **PSA/SEM 기반 규칙 배치**(GrainGeo,
>   seed 1–5)로 유지 = **압축 물리 미시뮬** → 우리 predict-from-powder 차별 유지; ② 캘린더링은
>   **reconstruct-then-compress**(ElastoDict) → 우리와 형제·직교(§C 참조).
> - **🆕 새로 드러난 우리 공백 2건 (이 덱이 아니었으면 몰랐다)**: ① **DEM 슬러리 믹싱 + "2nd solvent" 모세관
>   가교로 CBD migration 억제**(슬 34, ACS EL 10 (2025) 6223-6235) — **같은 도구(DEM), 다른 물리(습식·모세관)**
>   → `positioning_vs_geodict.md` 의 "DEM은 우리 것" 뉘앙스를 **"건식 압밀 + granular constriction σ + 소성 MPM"**
>   으로 좁혀 다시 써야 함; ② **OWRK 기반 work of adhesion·계면에너지 실측**(슬 33) = 우리 DEM 부착
>   파라미터(DMT/JKR) 문헌 차용을 **측정량으로 바꾸는 경로**.  둘 다 **정본 미보유 → 수치 인용 금지.**
> - **🆕 우리에게 유리한 새 논거 1건**: 슬 22 **"황화물 SE·폴리머는 *측정 과정 자체가* 구조를 왜곡한다"**
>   (공기 부반응 / 열손상) ⇒ **재구성(top-down)이 원천적으로 취약한 소재계에서 bottom-up 생성의 가치가 커진다**
>   = 우리 positioning의 *소재-특이* 정당화(기존 문서에 없던 각도).  ⚠ 정본(Chem. Eng. J. 522 (2025) 167791 /
>   AEM (2026) e05319) 확보 전 **인용 금지**(digest §13-3).
> - **저비용 흡수 1순위**: **REV/voxel 수렴을 *비용축과 함께* 한 장에 보고하는 그림 양식**(슬 19 —
>   voxel 50–600 nm × domain 15→90 µm × 메모리/시간).  우리 domain·voxel 선택 근거 문서화 공백을 메움.
> - ⚠ **소재계 혼재 주의**: 덱의 캘린더링·CBD migration·OWRK·DEM 믹싱은 **LIB 액체계(NCM622/811+PVDF/NMP)**,
>   구조 생성/검증만 **황화물 ASSB(NCM711+LPSCl+NBR)**.  같은 표에 섞지 말 것.
>
> **[Moon26-CAU]** `talks/moon2026_cau_llm_agent_battery_automation.md` — **문장혁(중앙대 에너지시스템),
> "AI 기반 배터리 연구 자동화: LLM 기반 연구 분석에서 AI-Agent 전극 모델링까지"** (전지기술 심포지엄 2026
> 기술세션 3-4, 8/21, 자료집 pp.297–318; **덱 실물 전 22 pp 독립 재판독 2026-08-03**, 사용자 분류 `(미분류)`).
> 본체는 **LLM 다중 에이전트(BEARS)** 지만, 04부(슬 25–39)가 통째로 **전극 미세구조 생성–검증–FEM** 이라
> 우리 DEM 축과 직접 겹친다.  ⚠ **소재계는 흑연 음극(LIB)** — 황화물 ASSB 아님.  같은 표에 섞지 말 것.
> - **🆕 그들 파이프라인 = ARTISTIC 골격 + 에이전트 운전** (슬 28, 재판독으로 새로 편입):
>   `합성 실험 설계 → 제조 물리 모델링(Slurry→Drying→Calendering) → 전극 물성 계산(전자전도도·굴곡도·
>   활성표면적·밀도) → 결정론적 학습(surrogate) → 다목적 최적화` + 실험설계로 되먹임.  단계 대 단계로
>   `papers/ngandjong2021_dem_calendering_digital_twin.md`·`papers/duquesnoy2023_ml_multiobjective_manufacturing_optimization.md`
>   와 대응한다 ⇒ **BEARS는 새 물리가 아니라 ARTISTIC 파이프라인의 자동 운전 버전**.  우리 차별은
>   `positioning_vs_geodict.md` 가 좁힌 정의(**건식 압밀 + granular constriction σ + 소성 MPM**)로 그대로 유지.
> - **🆕 우리 bimodal 명제와 같은 물리, 다른 도구 — 단 트레이드오프까지 옮길 것** (슬 37–38):
>   흑연 전극 **80개(Single 55 / Binary 19 / Gradient 6)** 를 고정 로딩(**30 × 30 µm footprint · 8 mg/cm² ·
>   95:3:2**)에서 생성 → 구조공간(`D_eff = D·ε^β`, τ_z vs ε, 가이드 α=1.9 Ebner/1.7/1.5 sphere) → **5개만**
>   전기화학 검증.  **3C: HC05 binary 56.8 > HC06 53.4 > GRD01 45.4 > SPH010 33.6 > HC01 single 16.8 mAh/g
>   (= 3.38×)**, 그러나 **0.5C 에서는 binary 가 single 대비 −6.4 %**.  ⇒ 우리 bimodal DEM 결과를 번역할 때
>   **"고율에서만 역전"** 으로 써야 정확하다(고율 이득만 인용하면 문헌 부풀리기).  ⛔ 덱 소환값, 절대값 인용 금지.
> - **🆕 굴곡도 단독으로 rate 를 설명 못 한다는 외부 관찰**: **SPH010 은 τ_z ≈ 1.55 로 5개 중 최저인데 3C 순위 4위**.
>   우리 DEM/BVSE 문서의 "단일 기술자로 순위 매기지 않는다" 규율의 외부 근거.  ⚠ SPH010 만 입자 형상이 달라
>   (구형) 변수 분리가 안 돼 있다 — **관찰까지만, 인과 단정 금지**.
> - **🆕 확보 1순위 정본 (`papers/` 미보유)**: 슬 32가 인용한 **Chouchane, Yao, Cronk, Zhang, Meng,
>   "Improved Rate Capability for Dry Thick Electrodes through FEM and Machine Learning Coupling",
>   *ACS Energy Lett.* 2024, 9, 4** — `Library of Real Particles → Stochastic Generation → FEM → 입자별 평균 SOD →
>   Random Forest` 워크플로.  **Chouchane 은 ARTISTIC(Franco) → Meng 그룹 계보**라 우리 DEM 트랙의 직접 선행이다.
> - **🆕 검증 지표 공백 노출**: Validator Agent 가 생성 구조에 **8종 구조 검증 지표**(형태·수송·통계)를 돌린다고만
>   적혀 있고 항목은 미공개(digest Q7).  우리 DEM 산출 구조에도 같은 종류의 **고정 검증 세트**가 없다 —
>   `kb/open_items.md` 후보.
> - **🆕 파이프라인 상하류 접점이 포맷 수준까지 특정됨**: 슬 39 Simulator 단계의 solver 실행이 **DIS / EIS / P2D**.
>   우리 M5(P2D 파라미터 export)의 소비자가 구체화됐다.  또 그들 메모리층 이름이 **`docs/knowhow (INDEX.md)`** 로,
>   우리 `litdb/INDEX.md` 와 **같은 부품**이다 — 우리에게 없는 건 저장소가 아니라 그 위의 orchestration 루프.
> - ⚠ **덱 등급**: BEARS 는 arXiv, Battery-Sim-Agent 는 ICLR 2026 under review.  **수치 인용 금지**,
>   구조·절차만 가져온다.

## A. 압밀 / porosity (E_SE 강성이 floor를 정한다)

> ⭐⭐ **2026-10-09 추가 — [Miss26] 가압 중 ↔ 놓은 뒤 두께를 *같은 다이에서* 잰 황화물 SE · NMC 실측 (litdb 정본 안에서 처음) — ps45 실험↔DEM 공극 차이의 스프링백 가설 (a) 크기 검사.**
> (`papers/miss2026_insitu_conductivity_porosity_pressure_compaction.md`, *ACS Appl. Mater. Interfaces* 18, 32830 (2026), Roling 그룹 — **단일상 펠릿 (SE · CAM 각각)**, 복합체 없음)
> - **장치**: 스프링 일정압 셀 · 경화강 피스톤 + PEEK 하우징 · 마이크로미터 (1 회 5 µm) · **피스톤 압축만 교정** (Eq. 1: d_sample = d − d_pistons(p)) · 다이 반경 순응 · 벽 마찰은 [미확인] · **단계 하중** (매 단계 110 kPa 로 놓았다 다시).
> - **Table S2 재계산 — 300 MPa 다이 안 두께 회복: µc-Li₅.₅PS₄.₅Cl₁.₅ 1.6 % · pc-NMC622 7.9 %** (전 범위 SE −0.3…+2.8 · CAM +0.7…+8.6 %) · 다이 밖 (400 MPa 뒤, 판독) SE +6.5 % · CAM +1.7 % (⚠ CAM 은 다이 안 놓은 뒤보다 5 % 얇다 — 저자 무언급).
> - **우리 ps45 (1저자 숫자)**: 실험 (다이 안 · 하중 제거 후) − DEM (300 MPa 판 정지 · 판 고정 이완) = +9.3 · +5.7 · +6.8 · +6.9 · +9.2 %p (10:0 · 7:3 · 5:5 · 3:7 · 0:10) ↔ 스프링백만으로 메우는 데 필요한 두께 회복 12.6 · 7.4 · 9.1 · 9.3 · 13.0 %.
>   이 논문 단일상 회복을 씌우면 (`derived(ours)`, Δε = (1 − ε)·회복): SE 같은 1.6 % → −1.1…−1.3 %p · pc-CAM 같은 7.9 % → −5.6…−6.2 %p ⇒ **스프링백 = 차이의 일부 (≈1–6 %p) · 10:0 · 0:10 은 CAM 같은 위 끝에서도 ≥3.5 %p 남는다 · 7:3 만 다 설명될 수 있다.**
> - ⛔ 한정어: Li₅.₅PS₄.₅Cl₁.₅ ≠ Li₆PS₅Cl · pc-NMC622 만 (SC 자료 없음) · 단일상 ≠ 복합체 (복합체가 두 상 사이라는 것도 가정) · 단계 하중 ≠ 단조 · CAM 위 끝 (7.9 %) 이 다이 밖 +1.7 % 와 모순 · SE 진밀도 2.0 → 1.87 이 −1.7…−1.9 %p 를 따로 준다 → **미측정 손잡이 둘로 메울 수도 넘길 수도 있다 = 비식별** (`docs/reviews/codex_ps45_porosity_verdict_20261001.md` §3).
> - ★ **같은 카드의 부수 표적 둘**: ① 순수 SE 300 MPa 공극 = 가압 중 7.1–7.6 % · 다이 안 놓은 뒤 8.6 % (재계산 — 본문 미인쇄) = 원장 `CL-94` 의 빈 외부 앵커 **후보** (원장 미수정) ② 우리 적합 Heckel P_y ≈ 220–245 MPa (µc-Li₅.₅PS₄.₅Cl₁.₅ 가압 중, R² 0.98) ↔ DEM 순수 SE 138 MPa — frame[3] 이 비워 둔 실험 Heckel 의 첫 후보 (조성 · 프로토콜 · 규약 다름).
> - ⇒ **판별 실험** = 우리 5 조성을 이 장치 방식 (가압 중 두께 + 같은 다이 놓은 뒤 두께 + 피스톤 교정) 으로 — 두께 정밀도 ≲1 µm 필요 (135 µm 전극에서 1 µm ≈ 0.56 %p) · 놓은 뒤 두께를 두 하중 (≈0.1 · 수 MPa) 에서 재 계면 틈을 가른다.

> ⭐⭐ **2026-09-11 추가 — [Xu23] 후속편은 압력축을 밀지 않았다. *없앴다.*  ⇒ 위 [Ngandjong21] 판정이 계보 확정이다.**
> (`papers/xu2023_realistic_am_shape_cgmd_calendering.md`, *J. Power Sources* 554 (2023) 232294 — 같은 그룹 2 년 뒤)
> **왜 지금**: 바로 아래 [Ngandjong21] 블록이 *"압력축이 정말 필요하면 남은 후보는 ref [33]/[36] Xu 2023 이고
> 정본에 없다"* 로 닫혀 있었다.  그 후보를 열었다 — **답은 "없다"** 다.
>
> ⛔ **본문·SI 전수 grep: `MPa` 0 회.**  논문 전체에서 `Pa` 단위로 적힌 수는 **슬러리 NPT 배로스탯 10⁵ Pa
> (= 0.1 MPa = 1 atm)** 하나뿐이고 `GPa` 는 전부 탄성계수다.  압연 실험 조건은 *"various applied pressures"*
> 라고만 적힌다.  ⇒ **공정 축 = compression degree (CD, 두께감소율 %) 하나.**
> ★ **그런데 잴 수 있었다** — 압연기(**BPN250**, People & Technology), 라인속도(**0.54 m/min**), 롤온도(**60 °C**)가
> [Ngandjong21] 과 **동일**하고 그쪽은 **FlexiForce 힘센서 필름**으로 갭→압력을 환산해 0–156 MPa 축을 만들었다.
> ⇒ *"못 했다"가 아니라 "안 했다"*.
>
> **CD 전수** (digitized; stated 5 점을 **≤0.02 %p** 로 재현해 검증 — 47.35 / 23.50 % · CD 15.35 / 24.75 / 32.67 %):
> sim **96 % AM**: `CD 0 → ε 47.35` · `15.37 → 37.99` · `24.76 → 30.50` · `32.68 → 23.48` · `35.18 → 21.23` · `36.11 → 20.39`
> sim **94 % AM**: `0 → 55.07` · `15.70 → 46.84` · `25.49 → 39.90` · `34.32 → 32.26` · `38.72 → 28.26` · `42.17 → 24.95`
> exp **96 %**: `0 → ≈47.5` · `25.27 → 28.72` · `28.73 → 27.66` · `30.92 → 25.07` / exp **94 %**: `0 → ≈55.2` · `32.13 → 31.06` · `36.86 → 26.84` · `39.72 → 25.84`
>
> ⛔⛔ **이 두 값(20.4 / 25.0 %)을 위 "강체 floor 사다리"에 넣지 말 것 — floor 가 아니다.**
> 마지막 구간 기울기가 **dε/dCD ≈ −0.90 %p/%**(96 %) · **−0.96**(94 %) 로 **가파른 채 끝난다**(`derived(ours)`).
> [Ngandjong21] 이 줄 수 있었던 *"86 → 156 MPa 에서 Δε = 0.1 %p = 진짜 포화"* 판정을 **이 논문은 줄 수 없다.**
> ⇒ **계보 5 편 중 floor 를 판정할 수 있는 것도 [Ngandjong21] 하나뿐이다.**
>
> ⛔ **[Ngandjong21] 의 P↔ε 를 빌려 CD 에 MPa 를 붙이는 것도 안 된다**: 같은 96:2:2 인데 **압연 전 실측
> porosity 가 42.15 %(stated, Ngandjong) vs ≈47.5 %(digitized, Xu) = 5.4 %p 차** ⇒ **코팅·건조가 다른 침대**다.
> 같은 압연기라는 사실은 침대가 같다는 뜻이 아니다.  ★ 조건부로 말할 수 있는 최대치: 실험 최대 CD 30.9 %
> 에서 ε 25.1 % 는 Ngandjong 이 **86–156 MPa 에서 도달한 26.2 %** 와 같은 이웃이다 ⇒ *"Xu 의 압연은 대략
> 그 축의 끝(≲156 MPa)에 있고 넘지 않는다"* — **성립하지 않는 가정(같은 침대) 위의 진술**임을 반드시 병기.
>
> ★ **얻은 것 하나 — CD 축이 거의 두 배 길어졌다**: [Ngandjong21] 실험 최대는 ε 42.15 → 26.23 % ⇒
> **CD ≈ 21.6 %**(`derived(ours)`, 고체부피 보존), [Xu23] 는 **sim 42.2 % · exp 39.7 %**.
> 그리고 그 축은 **변위 제어 + 해제·완화** = 우리 MPM `--protocol hold`/`release` 와 **같은 종류**라
> *"모델 ↔ 모델"* 비교에는 오히려 더 쓸 수 있다.
>
> ★ **springback 함의값** (`derived(ours)`, ⛔ 논문 값 아님 · 가정 3 개[바닥 고정 · 고체부피 보존 · ε 는 해제 후]):
> 시뮬 점을 항등식 `ε = 1 − (1−ε₀)/(1−CD)` 에 넣으면 잔차가 **단조 증가**하고 두 조성이 **독립적으로 같은 곡선**을 낸다 —
> 함의 두께회복 **+0.33 %(CD 15) → +2.20(CD 33) → +3.52 %(CD 36)** [96 %] · **+0.26 → +3.51 %(CD 42)** [94 %].
> ⇒ 우리 `--protocol release` 팔의 **첫 비교 표적**(규모 감각: CD 40 % 급에서 수 % 수준).  **값 인용 금지.**

> ⭐⭐ **2026-09-27 추가 — [Qin26] = [Xu23] 의 이중층 확장.  설계한 공극 경사는 건조 뒤엔 살아 있지만 캘린더링에서 *뒤집힌다*.**
> (`papers/qin2026_bilayer_cathode_cgmd_dem_graded_thick_electrode.md`, ChemRxiv 2026 **프리프린트 · 비심사** — 같은 그룹 · 같은 XCT 실형상 라이브러리)
> **인쇄값**: 층 평균 공극률 (아래 / 혼합 / 위) — 설계 (94:6 위 · 96:4 아래) c0 **0.481 / 0.546 / 0.576** → c40 **0.325 / 0.284 / 0.259** ·
> 역순 c0 **0.573 / 0.563 / 0.482** → c40 **0.271 / 0.270 / 0.327** = **두 적층 순서 모두 대비가 역전** (0 교차 ≈ 명목 11–12 %, `derived(ours)`).
> 혼합 영역 9.2 → 12.4 µm (설계) · 8.4 → 16.2 µm (역순) · τ_z c40 20.91 · 14.89 vs 94:6 단층 7.03.
> ⛔ **압력축 없음** — [Xu23] 과 같이 명목 c0–c40 (두께감소 %) 뿐이라 MPa 환산 불가 · 1 실현 · 측면 31 µm ≈ 최대 입자의 2.2배 · SI 미첨부 · 액체계 LIB.
>
> ★★ **카드의 파생 한 줄** (`derived(ours)` — 인쇄 공극률 + 조성 + 논문이 적은 ρ 4.65 / 0.95 g cm⁻³): c40 에서 네 층 영역 φ_AM = **0.556–0.565**
> (Fig 5 판독 0.564–0.580 이 독립 확인) ⇒ ε = 1 − φ_AM*·(1 + V_CBD/V_AM) 가 c40 대비 크기 0.061 을 재현한다.  **직렬 층의 영모형은 같은 변형률이 아니라
> 같은 응력**이고, 논문의 '균일 압축' 기준은 c40 대비의 **부호부터** 틀린다.  층별 두께감소 94:6 ≈ 41–43 % · 96:4 ≈ 23 % (두 순서 동일) = 조성이 분배를 정한다.
>
> ⛔ **그 규칙 (같은 φ_AM) 은 우리 DEM 으로 옮겨지지 않는다 — 2026-09-27 LHS 130 대조** (stoic-knuth `docs/data/lhs_union_20260927/lhs130_union.tsv` 의
> `phi_am_sphere` 대 `se_of_solid_vol` · 구간 중앙값 + OLS · 빠른 점검, 스크립트 비커밋): AM-rich (SE/고체 < 0.35, n = 68) 에서도 φ_AM 이 SE 비율을 따라
> **떨어진다** — 기울기 **−0.35 ± 0.03** (AM/SE 크기비 · PSD 를 통제해도 −0.34 ~ −0.36) · 구간 중앙값 0.686 (< 0.2) → 0.639 (0.2–0.3) → 0.587 (0.3–0.4).
> Qin 은 CBD 가 고체의 17 % 인 층과 24 % 인 층의 φ_AM 차가 0.009 이하다 (우리 기울기라면 0.024).  ⇒ 우리 SE 는 AM 골격 틈을 채우기만 하지 않고 AM 을
> **벌린다** (크기비가 클수록 덜 — ln 비당 +0.017, t = 4.3).  **옮겨 오는 것은 역학 원리 하나** — 층별 공극률 ≈ 같은 조성 단일 침대의 300 MPa 값 (같은 응력 영모형).
> 무른 미세상이 많을수록 더 치밀해지는 **방향**은 두 계가 같다 (LHS ε_union 중앙 24.2 → 17.3 → 10.5 %).  ⚠ 모델 대 모델의 차이다 — 어느 쪽이 실물에 맞는지는 말하지 않는다.
>
> ★ **규약 경고의 LIB 판**: 한 논문 안 공극률 경로 둘 — Fig 5 복셀 영역 가중 − Fig 4a = **+0.021 (c0) → +0.030–0.035 (c40)**, 압축할수록 커지는데
> 논문은 어느 경로인지 적지 않는다.  우리 ε_sphere ↔ ε_union (09-27 LHS 130 중앙 9.89 → 13.60 % · lhsx 64 −4.26 → 6.55 %) 과 같은 문제 ⇒ 공극률 열·축마다 규약 표기.
> ⛔ **인용 금지**: "이중층 τ_z 가 단층의 2–3배" — **다른 공극률끼리의 비교**다 (같은 ε ≥ 0.35 에서 ≈ 0.84–1.33배).  공극률 · τ · 스프링백 · 혼합 폭 값의 ASSB 전이.

> ⭐⭐ **2026-09-11 추가 (2판 재판독) — [Ngandjong21] 압력축 0–160 MPa 전수.  판정 = *앵커가 아니라 경계*.**
> (`papers/ngandjong2021_dem_calendering_digital_twin.md` **rev2**, *J. Power Sources* 485 (2021) 229320)
> **왜 지금**: 바로 위 [Vijay25] 와 `galvezaranda2024_*`·`galvezaranda2025_*` 가 *"압력이 필요하면 진입점은
> `ngandjong2021` 의 0–160 MPa"* 라고 **세 번** 가리킨다.  그 진입점을 실제로 열어 전수 디지타이즈했다
> (900 dpi 렌더 + 축 눈금 캘리브레이션; **stated 6 점을 ≤0.15 %p 로 재현**해 검증 — Fig 5 의 점선 라벨
> 31.5/30.7/27.8/27.2 % 가 우리가 읽은 7.4/31.8/67.8/106.6 MPa 와 일치해 **다른 그림이 표를 확인**한다).
>
> **실측 5 점** (P MPa → ε %, ±1σ): `0 → 42.15 ±2.00` · `5.92 → 32.09 ±1.28` · `55.9 → 28.80 ±0.61` ·
> `86.0 → 26.33 ±0.80` · `156.0 → 26.23`.  **시뮬 7 점**: `0 → 41.59` · `2.9 → 34.86` · `7.4 → 31.52` ·
> `31.8 → 30.70` · `67.8 → 27.85` · `106.6 → 27.23` · `155.7 → 27.03`.
> (0/5.92/86 의 실측값과 41.6/31.5/27.2 의 시뮬값은 **stated**, 나머지는 digitized = **추세용**.)
>
> ⛔ **T2 — 압력축이 겹치지 않는다 (이 축에서 가장 중요한 한 줄).**  그들 P_max = **156 MPa** 는 우리
> Heckel knee **P_y = 138 MPa** 바로 위이고 우리 생산점 **300 MPa 의 52 %** 다.  게다가 densification 의
> **63 %가 5.92 MPa, 99 %가 86 MPa 안에서** 끝난다 ⇒ **우리가 관심 있는 post-knee 소성 구간에 그들 점이 0 개**다.
> 86 → 156 MPa 에서 곡선이 **평평**(Δε = 0.1 %p)하므로 300 MPa 로의 외삽은 무정보다.
> ⇒ **[Vijay25]·[GalvezAranda24/25] 가 이 카드를 "압력축의 입구" 로 가리킨 것은 맞지만, 판정은 "입구이자 벽" 이다.**
> 압력축이 정말 필요하면 남은 후보는 **ref [33]/[36] Xu 2023 (JPS 554, 232294)** 이고 정본에 없다.
>
> ⛔ **Heckel P_y 인용 금지** — 우리가 그들 점을 `ln(1/(1−D)) = K·P + A` 로 옮겨 봤다(`derived(ours)`, 논문은
> Heckel 을 하지 않는다): 창에 따라 **408 / 740 / 410 / 1,284 MPa** 로 **3.1배** 흔들리고, R² 0.99 짜리 창은
> **n = 3 · 자유도 1** 이다.  ★ **살아남는 진술은 하나** — 모든 창이 **P_y ≫ P_max(156 MPa)** 를 준다 ⇒
> *이 전극의 Heckel-선형 소성 구간은 탐색 범위 위에 있고, 26 % floor 는 소성 종료가 아니라 **강체 NMC 골격의
> 잼(jam)** 이다.*  ⚠ 그들 ε 는 **springback 후(out-of-die)** 라 in-die Heckel 인 우리 P_y=138 과 **같은 양이 아니다**.
>
> ⚠ **T4 — floor 는 "밴드 앵커" 로만 조건부 전이.**  그들 exp floor **26.2 %** 는 (a) 진짜 포화이고
> (b) 소재가 **E 200 GPa 강체 96 wt% + 무른 CBD 4 wt%** 라 문헌에서 가장 **순수 강체구에 가까운 침대**다.
> ⇒ 이 표의 **강체 floor 사다리**에 실험 검증된 점 하나를 더한다:
> | 침대 | floor | 조건 |
> |---|---|---|
> | 우리 강체구 DEM | **~20 %** | 소성 형상흐름 없음 |
> | **[Ngandjong21] NMC111 96 wt% 압연** | **26.2 %** (exp) / 27.0 % (sim) | **≤156 MPa, 실험 검증** |
> | [Varkey26] halide | **21 %**(separator) / **37 %**(cathode) | @350 MPa |
> | 소성흐름 (MPM / Minnmann) | **~10 %** | 300 MPa |
> ⚠ **조성이 교란**이다(그들 AM 96 wt% vs 우리 62–88 wt%) ⇒ **수치 동일성 주장 금지, "E_SE 강성항이 필요하다"
> 는 밴드 근거로만.**
> ★ **그 대신 전이되는 것은 기전 진술이다**: **압력을 1.8배(86 → 156 MPa) 올려도 0.1 %p 밖에 안 움직인다**
> ⇒ **floor 를 깨는 것은 압력이 아니라 기전(소성 형상흐름)** — frame[5] DEM↔MPM 분업의 **가장 값싼 외부 증거**
> (우리 데이터가 아니라 남의 실험이라 순환이 아니다).
>
> ⚠ **T12 — porosity 규약이 두 겹으로 미상이라 ±1 %p 비교 자체가 근거 없다.**  ① 논문은 *"PorosityPlus 로
> 2 % 팽창을 빼고 계산"* 이라고만 하고 **ε_sphere(겹침 이중계상) vs ε_union 을 명시하지 않는다**
> (우리 real_14 에서 그 오프셋은 **1.251 %p**).  ② 그들 ε 는 **플레이트를 되올린 뒤** 값이고 우리는 **하중 중/hold** 다.
>
> ⚠ **T3 — knee 는 "미해상" 이 정답이다.**  0 과 5.92 MPa 사이에 실측점이 **없어** 상한만 확정된다(< 5.92 MPa).
> ⛔ 1판 카드의 *"knee ≈ 5–10 MPa"* 표기는 **2판에서 철회**했다.  우리 P_y 138 MPa 대비 **≥23배**지만
> 두 knee 는 **같은 양이 아니다**(육안 꺾임 vs Heckel 1/K).  ★ 방향은 정합 — knee 는 **하중을 지탱하는 가장
> 무른 상의 강성 × 부피분율**이 정하고, 그들은 무른 상(CBD E 2 GPa)이 **4 wt%** 뿐이라 knee 가 강체 재배열
> 단계에 있고 우리는 SE(E_eff 1.35 GPa)가 **18–50 wt%** 라 SE 자체가 하중경로다.  ⚠ **가설**이다.
>
> ★ **T6 — springback 에 숫자가 붙었다** (이 축에서 정본이 비어 있던 자리).  Fig 2A 압입 언로딩의
> 잔류깊이가 **exp ≈ 0.84 · sim ≈ 0.75 d_max** ⇒ **탄성회복 16 % (exp) vs 25 % (sim)**, 모델이 **~1.5배 더 튕긴다**.
> `galvezaranda2024_*` 카드가 *"springback 숫자 0건"* 이라 적은 축에 **이 카드가 정량 표적을 공급**한다.
> ⚠ **압입 회복이지 압연 springback 이 아니고**, LIB 전극이다.
>
> ★ **frame[2] 분류표의 "종 (ii) — 단계마다 FF 교체" 의 *원형*이 이 논문이다.**  바로 위 [Vijay25] 블록의
> 표가 `[Alabdali23]` 을 예로 들며 *LJ 우물 ×19–455 · k_n ×1000 · µ ×780* 이라 적는데, **그 관행의 출처가
> 여기이고 배수는 여기가 더 크다** (Table S1→S2, `derived(ours)`): **LJ 우물 AM ×3.0×10⁵ · CBD ×3.5×10⁶** ·
> **k_n ×62.5** · **X_u ×1,000** · γ_n ÷3 · ν 0.15 → 0.3.  ⚠ **두 번째 불연속**: 같은 건조 전극을 CGMD 는
> **X_u = 15**, DEM 은 **X_u = 0.001** 로 다룬다 = **15,000배** (완화조건: 점착항이 LJ↔SJKR 로 바뀐다).
> ⇒ **우리 18× 연화 방어 논거 강화**: 우리는 *물성을 명시하고 그 위에 프록시를 얹어* **반증 가능**한 (i) 종이다.
>
> ⚠ **부수 게이트 — 마찰 X_u = 0.001** (Bazzoun μ = 0.4 의 **1/400**, 사실상 무마찰).  [Vijay25] 의 0.012–0.015
> 보다도 **한 자릿수 더 작다** ⇒ **그들 패킹 결과를 마찰로 해석하지 말 것.**
> ⚠ **CED(SJKR) 는 물성이 아니다** — SI 단위 환산(`derived(ours)`, 1 pg µm⁻¹ µs⁻² = 1 kPa)으로
> **AM 0.6 GPa · CBD 0.07 GPa** = **공정압력(5–160 MPa)과 같은 자릿수 이상**이고, 본문 스스로
> *"CED 를 올리면 E 도 올려야 한다"* 고 적어 **E 와 교락**돼 있다.  **구조(끊김·재형성)만 전이, 값은 재보정.**
>
> ★ **재하율 — 그들 사다리는 우리 사다리의 반례가 아니다.**  평면속도 **4 점 (2e-3 / 1e-3 / 5e-4 / 2e-4 µm/µs,
> 10배 범위)** 에서 PSD·g(r) 이 불변인데, 그 시험은 **ε = 31.5 % 를 고정**하고 미세구조를 본 것이다.
> 우리 `--sub` 사다리가 깨지는 양은 **ε 그 자체**다 ⇒ **다른 양** ⇒ 반례도 검증도 아니다.
> ★ 그래도 방법론은 전이된다 — *"불변을 주장하려면 **어느 양에 대한** 불변인지 적는다"*.
> 참고로 그들 마하수는 `derived(ours)` **3.1×10⁻⁷ (vs c_P,AM)** ~ **1.4×10⁻⁶ (vs c_CBD)** 로
> 우리 MPM 규약 `--platen-mach 0.03` 보다 **10⁴–10⁵ 배 준정적**이다 (⚠ DEM↔MPM 이라 직접 비교는 아니다).



> ⭐ **2026-09-11 추가 — [Vijay25] (`papers/vijay2025_hybrid_cgmd_dl_slurry_microstructure.md`,
> *Energy Storage Mater.* 75 (2025) 103883) 는 이 축에 *값을 주지 않는다*.  게이트만 준다.**
> - **porosity 53.53 / 49.65 / 47.14 / 44.50 / 41.14 %** (압축도 0/15/20/25/30 %) 는 **액체 전해질
>   LIB(NMC-111)** 값이다 ⇒ [Duquesnoy20] 에 이미 건 게이트와 **같은 게이트**: LIB 는 30–40 % 공극을
>   *원한다*(전해질 자리).  우리 ASSB 10–16 % 와 **절대비교 금지**.
> - **압축 축이 "두께 감소율(%)" 이라 압력이 0건이다** ⇒ 우리 300 MPa servo · Heckel **P_y 138 MPa** ·
>   Bazzoun 400 MPa 포화와 **원리적으로 겹칠 수 없다**.  (같은 이유로 [Alabdali23] 도 겹치지 않는다.)
> - ★★ **이 논문이 채우는 것은 frame[2] "유효 프록시" 분류표의 *세 번째 칸*이다**:
>   | 종 | 정체 | 예 |
>   |---|---|---|
>   | (i) 실재 물성을 **연화** | 물성이 있고 빠진 기전을 E 로 lumping | **우리** E_SE 24 → **1.35** GPa (18×) · MPM 1.53 |
>   | (ii) 단계마다 FF **교체** | 물성 없음, 공정 단계 사이에 계수를 통째로 교체 | **[Alabdali23]** LJ 우물 ×19–455 · k_n ×1000 · µ ×780 |
>   | (iii) **애초에 물성이 없음** | bead 강성이 **유변학(밀도·점도) 피팅 파라미터** | **[Vijay25]** k_n **3.31–7.5 kPa** (`derived(ours)` k_n≡(4/3)E\* ⇒ E\* ≈ **2.5–5.6 kPa**) |
>   ⇒ **우리 18× 연화 방어 논거**: 우리는 *물성을 명시하고 그 위에 프록시를 얹었기 때문에 **반증 가능**하다.*
>   (ii)·(iii) 은 어떤 실험 물성과도 대조할 수 없다.  ⚠ (iii) 의 E\* 환산은 LAMMPS 규약 `k_n≡(4/3)E*`
>   를 가정한 우리 계산이고 **논문은 그 사상(mapping)을 하지 않는다** — 슬러리 bead 를 탄성고체로 읽을
>   의도 자체가 없다는 점을 함께 적을 것.
> - 부수 게이트: **마찰 X_µ = 0.012–0.015** (Bazzoun μ=0.4 의 **1/30**, 사실상 무마찰).  슬러리 윤활
>   상태라 물리적으로는 타당하나 **압연 단계의 FF 는 미보고** ⇒ 그들 porosity 를 *패킹*으로 해석하는 것
>   자체가 불가능하다.  ([Alabdali23] 은 건조 단계에서 µ 를 ×780 올린다 = 단계마다 다르다.)
> - ⚠ **짝지은 8런을 대응표본 검정 없이 판정했다** — Δ(hybrid − 순수물리) 부호가 **5/5 양수**(평균
>   **+0.67 %p**)인데 독립평균 95 % CI 중첩으로 "유의차 없음" 이라 적는다.  ⇒ 우리 prereg 규약
>   (쌍대응 SE · 8/8 수렴 보고, CL-33/34/41)이 **옳은 방향임을 보여주는 외부 반례**로만 인용할 것.

> ⭐⭐ **2026-09-03 추가 — [Duquesnoy20] (`papers/duquesnoy2020_calendering_ml_mesostructure_generator.md`) 는
> 이 축을 *반대 방향으로* 세운 유일한 문헌이다: porosity 가 산출이 아니라 **입력**이다.**
> - 그들의 압밀 물리는 **실험 다항식 한 줄**이 전부다 (코드가 정본, `ML__gap.m:20-21`):
>   `ε_cal = 0.843501·AM% − 0.723465·ε_init − 0.001324·T − 0.003061·Gap + 5.836e-6·Gap² + 0.007199·ε_init·Gap`
>   ⚠ **SI Eq. S2 의 두께항 부호가 오타**(+0.001·T)이고 **코드의 −0.001324 가 맞다** — SI 식으로 재구현하면
>   ε_cal ≈ 69 % 라는 비물리 값이 나온다. `mmc2.xlsx` 원자료 5조건 대조에서 **0.2–0.5 %p 로 재현** 확인(`derived(ours)`).
> - 생성기는 그 ε_cal 을 **목표 복셀수**로 바꿔 구를 던진다 (RSA, 겹침 β=0.7 허용, **최대반복·타임아웃 없음
>   = 실패 시 무한루프**). ⇒ **압밀 기전이 없다.** 우리 DEM servo(300 MPa, ε_sphere) / MPM `hold`(응력-정지
>   두께)와 **frame[1] 층이 다르다** — 층 1·2·3 을 전부 실험에 outsource 했다.
> - ★ **이 축에서 그들이 앞서는 단 하나 = 실험 앵커의 밀도**: **캘린더 54셀 + 비캘린더 29셀**, 4조성
>   (AM 94–96 wt%), **roll gap 1/5/25/27/44/100 µm**, **roll 60 °C · line 0.54 m/min · Ø25 cm 2-roll**,
>   압력은 Tekscan FlexiForce 로 별도 교정(`P = 189·exp(−gap/(0.21·T_uncal,incl.CC))`, Fig. S2) —
>   **조건이 전부 기록돼 있다**(`mmc2.xlsx` 재사용 가능). 실측 ε_cal **22.1–36.4 %**.
>   ⚠ **LIB(NMC111+액체)라 우리 ASSB 10–16 % 와 절대비교 금지** — LIB 는 30–40 % 공극을 *원한다*(전해질 자리).
>   살아남는 것은 **곡선의 모양**뿐: `~100 MPa 이후 포화` = 우리 Heckel **P_y = 138 MPa** knee ·
>   Bazzoun 400 MPa 포화와 **같은 자릿수**(세 독립 소스).
> - ⚠ **그들 in-silico ε_cal(29–42 %)은 실측(22–36 %)보다 통째로 높다** — 생성기가 다항식에 **전극 두께 대신
>   시뮬 박스 높이 100 µm** 를 넣기 때문이다(실험 T 138–180 µm 밖, **28 % 아래 외삽**, `ε_cal +10.3 %p` 계통
>   이동; `derived(ours)`, 논문·SI 미언급). 그리고 두께 갱신식이 **질량 비보존**
>   (`z=z₀(1−Δε)` vs 정답 `z₀(1−ε_i)/(1−ε_c)`)이라 **압력축을 따라 면적로딩이 최대 +12.2 % 드리프트**한다
>   ⇒ 그들 z 컬럼으로 로딩을 계산하면 안 된다.
> - **gap 제어 = 우리 `--protocol hold` 와 같은 부류인가 → 아니다, 더 약하다.** 우리 hold 는 재료가 응력을
>   쌓다 멈추는 **동역학**이 있어 "정지 프레임이 값을 정한다"는 우리 취약점(플래튼 정본 rev1–6)이 생긴다.
>   그들은 그 단계를 회귀식으로 **대체**해 임의성이 없는 대신 **식 밖으로 한 발도 못 나간다.**
>   ⇒ 어느 쪽도 완결이 아니고, **우리 쪽이 반증 가능하다.**

> ⭐ **2026-08-05 추가 — [Famprikis19] (Nature Materials 2019 리뷰, `papers/famprikis2019_fundamentals_inorganic_sse.md`) 가 이 축에 준 것**
> **DEM 을 하지 않는다(단어 0회). Bruggeman·tortuosity 식도 없다. 기공률·상대밀도·성형압·입경 수치도 없다.**
> 그럼에도 **DEM 이 왜 필요한지를 가장 권위 있는 형태로 정의해 놓은 문헌**이라 여기 기록한다.
> - **정량은 딱 2개**: 복합양극 SE 부피분율 **< 50 %**(에너지밀도 + **전자 percolation**) / **> 25 %**(**이온 percolation** 한계 회피) — 둘 다 **ref 68 = [Bielefeld19]**(우리 digest 보유). 그리고 **"이 문턱은 입도(분포)의 함수이며, 입자가 작을수록 전자·이온 문턱이 둘 다 낮아지고 전하이동 유효면적이 커진다"**(refs 68,74,76). ⇒ **우리 DEM 조성 sweep 의 경계조건으로 바로 사용 가능한 유일한 정량 제약.**
> - **ASR = t/σ** 이고 *"계면 임피던스 기여는 **복합체 단위부피당 이온접촉 면적** 에만 의존한다"*(ref 68) ⇒ **접촉면적을 계산하는 일 = 계면 임피던스를 계산하는 일.** 단 리뷰가 trade-off 를 명시: **"바로 그 접촉면적이 사이클 중 저항성 계면 형성·열화에 노출되는 면적"**.
> - **기공률 ↓ ⇒ 전도도 ↑**, 기구는 **grain–grain / particle–particle 접촉 강화** — **산화물(ref 55 = Kim 2016, hot-pressed LLZO **상대밀도↔기계물성**)·황화물(ref 58 = [Sakuda13], 우리 digest 보유) 양쪽에서 확인**. 기공은 **tortuous 경로 + 불균일 전류밀도**를 낳는다(단어만, 식 없음).
> - **`Fig. 1` 캡션이 기공률을 "비활성 부피"로 명시**: *"inactive volume (solid electrolyte, current collectors, **porosity**) should be minimized"*.
> - **황화물·보로하이드라이드는 연질이라 상온에서도 치밀화 가능**, 산화물은 소결 필요. **냉간가압이 랩 표준이나 스케일업·경질 산화물엔 제한적**(ref 118 Schnell). SPS 는 미세구조 정밀제어의 기준이나 **비용상 금지적**(refs 51,117). → `Fig. 7` 의 **'Pellet-type'(건식·냉간가압) vs 'Sheet-type'(슬러리)** 두 종착점이 우리 DEM 시나리오 분기와 정확히 대응.
> - 균열 전파 제어 인자 = **입경(ref 55)·기공률·기존 균열(ref 12)·기공 연결성(ref 137 Shen/Hatzell, 싱크로트론 토모그래피)** — **기공 연결성은 DEM 출력 그 자체**.
> - **Li 금속 항복강도 ~0.8 MPa**(ref 144 = Masias 2019, 탄성·**소성·크리프** 전부 (✅ 원전 보유 2026-11-24 `masias2019_li_metal_elastic_plastic_creep_properties` · 0.73–0.81 MPa = 인장 · 0.2 % offset · 1.2 × 10⁻³ s⁻¹ · RT · 크리프 n 6.56)) 이고 금속음극은 **MPa 급 압축응력** 하 ⇒ **Li 는 항상 소성 영역** = DEM Li 접촉모델의 σ_y 앵커.
>
> **★ 가장 중요한 한 줄 (포지셔닝)** — `Fig. 2` 의 방법 스팬 바를 보면 **NMR·MD 는 Å–nm 에서 끝나고 그 위는 곧바로 `Continuum modelling`·`Impedance spectroscopy` 로 점프한다. µm 입자 스케일의 이산(discrete) 역학 방법이 사다리에 없다.**
> 그런데 같은 그림의 **Device(mm) 칸에는 `Contact area` 가 서술자로 그려져 있다.** continuum 은 접촉면적을 **입력으로 받는** 방법이지 **만들어내는** 방법이 아니다.
> ⇒ **DEM 이 정확히 그 빈칸이다. 우리 repo 이름(DEM-DFT)의 정당화가 이 그림 한 장으로 끝난다** — DFT 가 왼쪽 끝(E_hop·E/G·γ·ESW), DEM 이 가운데(패킹·기공률·접촉면적·배위수), continuum/EIS 가 오른쪽. **deck 표지 슬라이드 1순위.**
> ⚠ 정직하게: 2019년에는 SSB DEM 문헌이 거의 없었다(우리 litdb DEM 논문 대부분 2020–2026). **리뷰의 오류가 아니라 연대적 공백** — 그래서 *"Famprikis 2019 가 정의한 빈칸을 2020년대 DEM 이 메웠다"* 는 서사가 성립한다.
>
> **DEM 입력 파라미터 조달 현황** (digest §6.2 전체 표):
> | 입력 | 조달처 | 상태 |
> |---|---|---|
> | 법선강성 k_n (∝E) | 우리 `elastic.json` relaxed-ion **E_VRH 22.06(comp1)/27.66(modelc) GPa** ↔ 리뷰 소환 실측 **E ≈ 20 GPa**(ref 108) | ✅ 자급 + 외부 앵커 일치 |
> | 접선강성 k_t (∝G) | 우리 **G_VRH 8.13 GPa** ↔ 리뷰 소환 **G ≈ 7 GPa** | ✅ 자급 + 일치 |
> | 점착 Δγ (JKR/DMT) | 우리 `adhesion.json` **γ_SE 1.211 / W_ad 1.107±0.027 J/m²** ↔ 리뷰 **γ_xfc 정의만(수치 0)** | ⚠ 정의 일치, 문헌 수치 없음 |
> | pull-off 응력 σ_adh | 리뷰 = **개념 + 계면저항과의 상관 실증(ref 107)**, 수치 없음 | ⚠ 우리 W_ad→σ_adh 환산 미수행 |
> | Li 소성 σ_y | **0.8 MPa** (ref 144 (✅ 원전 보유 2026-11-24 `masias2019_li_metal_elastic_plastic_creep_properties` · 0.73–0.81 MPa = 인장 · 0.2 % offset · 1.2 × 10⁻³ s⁻¹ · RT · 크리프 n 6.56)) | ⚠ **외부 조달 완료** |
> | SE 입자 σ_y | 없음 | ❌ 공백 |
> | 파쇄 판정 K_Ic | **리뷰에 수치 0** ("**미세구조 의존 → 실험으로만 결정**") | ❌ 공백 (litdb 유일 소환값 = [Fan26] 0.2–0.4 MPa·m¹ᐟ²) |
> | 마찰계수 µ | 리뷰에 **언급조차 없음** | ❌ 이 리뷰 밖 |
> | 혼합 제약 φ_SE | **25 % ≤ φ_SE ≤ 50 %** (ref 68) | ✅ **바로 사용 가능** |
>
> **조달 추천 (전부 litdb 미보유, 우선순위순)**: ① **ref 75** Froboese …**Kwade** 2019 *JES* 166, A318 — ASSB 전극의 **미세구조↔이온전도도**(tortuosity 실측) ② **ref 137** Shen, Dixit, Xiao, **Hatzell** 2018 *ACS EL* 3, 1056 — **기공 연결성↔덴드라이트, X-ray 토모그래피** ③ **ref 144** Masias 2019 *JMS* 54, 2585 — **Li 금속 탄성·소성·크리프** (✅ 원전 보유 2026-11-24 `masias2019_li_metal_elastic_plastic_creep_properties` · 0.73–0.81 MPa = 인장 · 0.2 % offset · 1.2 × 10⁻³ s⁻¹ · RT · 크리프 n 6.56) ④ **ref 55** Kim 2016 *JACerS* 99, 1367 — **상대밀도↔기계물성**(hot-pressed LLZO) ⑤ **ref 108** McGrogan 2017 *AEM* 7, 1602011 — E/G 실측 원전(시편 밀도 확인용).

- 문헌: Varkey(halide E=10.58) separator floor **21 %** / cathode **37 %** @350 MPa (강체 구, <20 % "추구 안 함").
- 우리: LPSCl pure-SE **~10 %** @300, real_14 **15.6 %** — 같은 압력 **약 2× 더 치밀**.
- ★ **porosity 앵커 출처 확정(Minnmann 2021 JES PDF 직접 확인, digest `docs/lit_minnmann2021_jes_charge_transport_bottlenecks.md`):**
  "Minnmann porosity 14 %/13–17 %"는 **Minnmann *2022* AEM Perspective가 아니라 Minnmann *2021* JES 040537**
  (NCM622+LPSCl, **압밀 380 MPa**, EIS-TLM **측정 40 MPa**; **복합 양극** avg 14 %, range 13–17 % @Table SIII,
  σ_ion,eff **0.17 mS/cm @ 42 vol% NCM**, **τ_ion 2.07 = √(tortuosity factor τ²=4.3)**)에서 옴 — **세 앵커
  전부 PDF 본문 stated 확인**. ⚠ **τ vs τ² 구분**: 논문 Fig 2b 세로축 = τ²(=σ_0·φ/σ_eff, Eq 4 = 우리
  τ_Laplace,eff 정의); 우리 2.07 = √(τ²=4.3). 인용 시 "τ_ion 2.07 (=√(τ²=4.3))" 병기. ⚠ 이 14 %는 **복합
  양극** porosity지 **pure-SE 아님**(이 논문은 pure-SE를 측정 안 함). **밀도 87 %@300 MPa = Sakuda 2013**
  (75Li₂S-25P₂S₅). **pure-SE 10 % = 우리 MPM 3D(σ_y 0.30) 보정 수렴값**(2021 JES/Sakuda cold-press 거동 위).
  2022 Perspective는 **porosity 수치 0개(전부 정성)** — 수치 cite 시 *반드시* 2021 JES/Sakuda를.
  (+ refs.bib @Minnmann2021이 엉뚱한 040502/abf3a3 가리킴 → **040537/abf8d7** 정정.) ⇒ 압력 **3종 구분 필수**:
  우리 **300 MPa = 제조(cold-press)** ≈ 그들 압밀 380 MPa; 그들 σ/cycling 측정 = **40 MPa**; 작동은 수~수십 MPa.
- 왜 다른가: (a) halide E가 우리 E_eff 1.35보다 ~8× 뻣뻣 → 더 높은 잔류 porosity (우리 MPM E-sweep과 정합);
  (b) 우리 DEM 연화 + MPM 소성 흐름이 강체 구 floor(~20 %) 아래로 도달.
- 인사이트: **우리 porosity 관계식에 E_SE(강성) 항 + 조성 항 필수.** ~20 %는 강체 구 하드 floor.
  Heckel `ln(1/(1−D))=K·P+A` 후보 (우리 R²=0.965, P_y=138). 둘 다 ~100 MPa 탄성→소성 무릎 (= 우리 P_y).
- ★ **[Ohno20RR] 순수 LPSCl 펠릿의 상대밀도도 연구실마다 흩어진다** (2026-09-25, `papers/ohno2020_interlab_ionic_conductivity_argyrodite.md` §3.8 — ⚠ SI 만 digest;
  상대밀도 = SI 의 blue 값, 주관 그룹 계산): **같은 배치** Li₆PS₅Cl, 성형압 275–441 MPa 의 6 랩 → 상대밀도 **81–95 % (86.7 ± 5.3 %, DERIVED) = 공극 13.3 ± 5.3 %**.
  성형압과 단조가 아니다 (C 370 MPa → 95 % · D 720 → 89 % · H 1000–2000 → 79–83 %) · 기하밀도 오차 사례 (C 의 시료 4 = **101 %**).
  ⇒ 우리 pure-SE 보정 표적 **~10 % @300 MPa** 는 이 실험실 간 폭 **안**이다 — 앵커를 점이 아니라 **±5 %p 밴드**로 다룰 근거
  (순수 SE 펠릿·같은 소재라 전이 문제는 없다; ⚠ 성형 유지시간·금형 등 프로토콜 미보고, n = 6).
- **So 2021** (LPS+Si, real E=24 + **H-cap** F_th=2/3·H·A_con): 연화 없이 rel.density 0.30→**0.98**@600 MPa →
  **항복캡이 우리 18× 연화 역할**. ⇒ '연화 irreducible'은 강체 구 본질이 아니라 *우리 DEM에 항복캡 없는 탓*
  (`elasto_plastic_feasibility.md`). Varkey '<20% 안 함'도 물리 floor 아닌 계산비용.
- ★★★ **정정 2026-08-25 — multi-contact `F_mc` 는 우리 18× 연화와 *부호가 반대다*** (원전 digest
  `papers/giannis2021_stress_based_multicontact_dem.md`; 그동안 Varkey 2026 의 2차 인용으로만 갖고 있었다):
  - 원전 결론 문장 그대로 — *"The new multi-contact approach is able to provide a **higher force at a given
    displacement** than the classical DEM"*. Fig 7·9 도 **MC-stress 가 최대겹침을 가장 작게** 만든다.
    ⇒ **침대를 뻣뻣하게 = 같은 압력에서 porosity ↑.** 우리 연화는 겹침을 **늘리는** 장치 = 반대 방향.
  - 그래서 `elasto_plastic_feasibility.md §1 경로 B` 와 `papers/varkey2026_*.md §7` 의 *"같은 증상(치밀영역
    **과강성**) 다른 처방"* 은 **틀린 서술**이다. 고쳐야 할 것은 과강성이 아니라 **under-stiffness**(고변형에서
    힘을 과소예측). ⚠ varkey 카드의 **Supplementary 절은 이미 "TN 단독이 FEM 을 under-predict"** 라고 옳게
    적어 두어 **본문 표와 SI 절이 서로 모순**이었다 — 이 정정으로 SI 쪽이 맞는 것으로 확정.
  - **우리 침대에 대입한 크기** (★ 우리 유도, 논문 수치 아님 — 유도·검산은 카드 §7-4):
    `ΔF/F = k·β·ν·C·(δ/d)`, k = 0.25…1.5 (논문 **자신의** 정규화 3종 × branch-vector 2종 = **6× 모호**),
    β = 1.65–5.17 (논문 전 범위, **LPSCl 실측 n/a**), ν = 0.37, C ≈ 6.5.
    | 우리 침대 | δ/d | ΔF/F | 필요 연화 18× → |
    |---|---|---|---|
    | pure-SE (Cronau ⟨δ⟩ ≈ 11 % of d) | 0.11 | **+11 … +205 %** | **20× … 55×** |
    | production 복합 (AM 차폐, ⟨δ⟩ 1.75 %) | 0.0175 | **+2 … +33 %** | **18× … 24×** |
    ⇒ **경로 B 는 18× 연화를 제거하지 못한다 — 오히려 늘린다.** 크기도 부족(힘 최대 3.05× vs 연화 18×).
    복합양극에선 사실상 무시 수준(+2…+33 %)이고 의미가 생기는 곳은 **pure-SE separator/펠릿뿐**.
  - **올바른 짝짓기**: 항복캡(경로 A)은 치밀영역을 *과도하게 물러지게* 만들고(Varkey SI Fig S1: Thornton–Ning
    단독이 5 mm 에서 FEM 9.7 vs **5.7**×10⁴ N), **F_mc 가 바로 그것을 되돌리는 짝**이다.
    ⇒ **F_mc = 연화의 경쟁자가 아니라 경로 A 의 파트너.** Varkey 스택(TN + F_mc)이 이미 조립된 레시피.
  - ⚠ **압력·소재 전이 한계**: Giannis 2021 의 최대 응력은 **유리 45 MPa**(우리 300 MPa 의 1/6.7)이고
    **porosity·상대밀도를 한 번도 보고하지 않는다.** "ρ>0.7 에서만 유효"는 **Varkey 의 서술이지 Giannis 의 것이 아님.**
    소재도 하이드로겔(23.3 kPa)·고무(1.85 MPa)·**유리(65 GPa)** 뿐 — LPSCl(22–24 GPa)에 그나마 가까운 건 유리.
    저자 outlook 이 *"elasto-plastic behaviour at **high stress levels**"* 를 **향후 과제**로 명시 = 우리 300 MPa 영역은
    이 모델의 검증 밖. 유리도 *"brittle 이라 **elastic part 만** 본다"*.
- **Bouvard 2000**: 경상↑ → 고압 porosity↑ (Astroloy 0.995→0.86 @0→35 vol% alumina) = 우리 AM↑→porosity↑;
  '온도↑→σ_y↓→압밀↑'은 우리 E_eff 연화의 실험적 정당화. **Martin–Bouvard 2003**: 거시응력이 E₂/E₁=10→100서
  <3% 변화 → **rigid-AM 가정 외부 면허**.
- **★ Doux 2020 (LPSCl + Li-metal, 실험, =우리 SE) — 18 % floor + 제조/작동압 분리**:
  - **LPSCl 펠릿 porosity 18 %** (rel.density 82.1 %, Table S2 80.3–84.9 %) **@370 MPa cold-press** →
    ★ **same-material 실측이 우리 "rigid-sphere ~20 % floor" 를 확증**(압력으로 못 닫는 잔류공극). 우리 pure-SE
    **10 %**(연화+소성)는 *이 18 % 아래로* 도달 → **연화/소성이 floor 를 깬다**는 논증의 직접 대조점.
    `docs/data/{doux2020_stack_pressure,densification_porosity_db}.csv`.
  - **제조압 vs 작동압 분리 (§8 명문장):** "펠릿은 이미 **370 MPa** 로 cold-press 되어 **작동 stack
    pressure(5–75 MPa)의 역학은 단락에 영향 없다**" → **제조압=압밀/porosity/Heckel**, **작동압=계면접촉/creep**
    가 *다른 물리* 임을 실험 분리. ⇒ 우리 **"300 MPa=제조(Heckel P_y=138) vs 작동 수~수십 MPa"** 인식의
    **권위 있는 LPSCl 근거**. Heckel P_y 도 *제조압* 무릎이지 작동압 아님 — 구분 흐려지지 않게 cite.
  - **soft 상이 공극으로 흐른다(거시물리 일치, 단 주체 다름):** Doux = **Li metal** 이 LPSCl 의 *기존* 18 %
    공극으로 creep(Li 항복 0.8 MPa, 작동압이 ~6–100×); 우리 MPM = **SE 입자 자신**의 소성 void-fill. 같은
    *종류*의 물리지만 **상(Li≠SE)이 달라** Doux 가 우리 SE 소성을 *직접* 검증하는 건 아니고 **간접 보강**
    (LPSCl 은 압력민감 soft/다공 시스템). ⚠ over-claim 금지.
  - ⚠ **Li-metal 단락 논문** → 단락시간·용량·dendrite 수치 전사 금지, **SE 압력-역학·porosity 만**.
- **★ Lee 2025 (LPSCl + NCM811 + VGCF + PTFE, 실험, 건식 co-rolling) — 작동압의 *공정-인과* 추가**
  (docs digest `docs/lit_lee2025_corolling_dryprocess_assb.md`; papers digest는 σ·CBD·파괴 owns):
  - **제조압 vs 작동압 *명시 분리*(공정 레벨):** 셀을 **500 MPa 로 press**(pouch CIP 500)하되 **2–5 MPa
    로 cycle** → 우리 **"300 MPa 제조(Heckel P_y 138) ≠ 수~수십 MPa 작동"** 인식의 *공정* 버전. 그들 제조
    500 MPa = 우리 300 MPa cold-press·Doux 370·Minnmann 380·Sakuda >350 과 같은 "수백 MPa 냉간가압" 계열.
  - ★ **작동압의 *인과*: 계면 품질이 작동압 하한을 정한다.** Doux 가 "**5 MPa 최적**"(현상)이라면 Lee 는
    **"co-rolling 으로 robust 융합 계면을 만들면 *2 MPa* 까지 낮춰도 >80 % 500 cyc"**(공정→작동압). 증거 =
    사이클 후 **계면 void-ratio**(SSE 대비, 75→2 MPa): **co-rolled 1.9→3.5**(거의 안 늘음) vs **freestanding
    4.0→15.5**(급증). → "**고압-제작 + 저압-운용**" 실용전략의 LPSCl 직접 실증 (Doux 비가역 이력과 결합).
  - **셀 압력 protocol = 우리 MPM servo/hold:** Supp Fig 25 **fixed gap**(ΔP≈−1.5/cyc) vs **constant
    pressure**(스프링, ΔP≈−0.1) ↔ 우리 **hold**(변위정지) vs **servo**(const-σ). 우리가 scaffold 에서
    servo→over-compact→**hold 채택**한 것과 같은 물리 (저압 장기 cycling 은 const-P 필요) → 우리 protocol
    선택의 실험 정당화. **압력 4종 위치:** 작동 하단 = Lee **2 MPa**(< Doux 5 < Minnmann 측정 40 < Cronau 5–50).
  - ⚠ **정량 압밀 porosity 없음** (void = *사이클 후 계면 void 상대비* ImageJ, 제조 porosity 아님) → 우리
    DEM 15.6 %/MPM 16.7 % 와 **직접 비교 금지**. densification CSV 의 Lee 행은 *압력-구분 컨텍스트*(작동압
    2/75 MPa retention)로만, **porosity 칸 비움**. 제조압도 500 MPa(우리 300 과 다름) → 밀도 절대 동일시 금지.
- **★ Sakuda 2013 (75/80Li₂S·25/20P₂S₅ glass, 실험, 황화물-기계물성 고전) — 우리 두 토대 앵커의 원전**:
  - ★ **E_SE 24 GPa 의 1차 출처**: 초음파 측정 **18–25 GPa** (75Li₂S·25P₂S₅ = **24**, 50Li₂S·50P₂S₅ = 18; 산화물
    50Li₂O·50P₂O₅ = 50 ≈ 2×). → 우리 **real-bulk 22–24** = Sakuda 24 ∩ Bazzoun 22.1(LPSCl). **E_eff 1.35(DEM)/1.53(MPM)
    = 이 24 의 18× 연화 프록시** — Sakuda 가 "real E 가 뻣뻣함"을 *측정*으로 확정 → "1.35 는 임의 아니라 *측정된 24 의
    연화*"라는 frame[2] 논거의 measurement 근거. ⚠ Sakuda 24 = *재료 고유 E*(hot-press 고밀도 펠릿 초음파) → 우리
    **real-bulk 칸에만** 매핑, *압밀-bed* E_eff 와 층위 다름(직접 동일시 금지).
  - ★ **"황화물은 상온 가압만으로 치밀화(room-temperature pressure sintering)" 의 1차 출처**: 산화물 LLZO 는 1000 ℃+
    소결 필요(Fig 1) vs 황화물은 냉간가압만으로 입계 소멸(Fig 2b→d, Fig 3 입자 유합). → 우리 **DEM cold-press @300 +
    MPM 소성 void-fill** 전제의 물리적 정당화. Sakuda SEM(입자 *유합·성장* = 진짜 SHAPE 변화)= 우리 **MPM morphology
    (코어보존+경계평탄화)가 모사하려는 바로 그 현상** → 강체-구 DEM 한계를 *실험이 직접 지적* → MPM 이 메우는 게 옳음(frame[5]).
  - ⚠ **밀도 앵커 PROVENANCE 정정**: 우리 "**87 %@300 MPa (porosity 13 %)**"는 **본문에 stated 되어 있지 않다.** 본문 stated =
    **">90 % @ over 350 MPa"** (porosity <10 %) 뿐. "87 %@300"은 **Fig 2a 곡선 digitized 추세값**(±, 본문에 300 MPa 정밀값
    없음). → cite 시 **"Sakuda Fig2a digitized ~87 %@~300 (TREND); stated >90 %@>350 MPa"**. 소재 = 75Li₂S·25P₂S₅ **glass**
    (≠ LPSCl). 우리 DEM pure-SE 90 % 는 **>350 MPa stated 와 정합**(300 digitized 와도 추세 일치하나 *압력 다름* 주의).
  - **σ-vs-P 무릎(Fig 4)**: 냉간 **0.31** / bulk **0.34 mS/cm** (75Li₂S·25P₂S₅), 70 MPa 서 ~10⁻⁴ 급상승→포화 = Bazzoun
    σ@400 포화 / 우리 Heckel P_y 138 / Doux 접촉@~25 MPa 와 **같은 계열**. ⚠ **σ 절대값(0.31) 전이 금지** — Li₃PS₄ glass σ ≪
    LPSCl(~1–3, ~10×↑), *형태/추세*만.
  - **"three-way agreement" 정직 재서술**: DEM(LPSCl, 300 MPa, ~10/15.6 %) ↔ Minnmann2021(NCM622+LPSCl 복합, 380 MPa,
    13–17 %) ↔ Sakuda(75Li₂S·25P₂S₅ glass, stated >90 %@>350) = **"황화물-유리계가 수백 MPa 냉간가압서 porosity ~10–17 %로
    치밀화"라는 *거동(추세)*의 3중 정합** — *같은 소재·같은 압력의 byte-identical 일치 아님.* Sakuda 기여 = same-family
    거동·E·물리 앵커(절대 porosity 정밀값은 LPSCl 쪽 Minnmann/Doux/우리 DEM 소유). `docs/data/densification_porosity_db.csv`.

- **★⭐(우리-랩) Kang & Shin 2025 (NCA+LPSCl, 실험+FEM) — bimodal 패킹 이득의 *역학적 대가* + NCA/LPSCl E 앵커**:
  - **bimodal 패킹 이득 = 우리 Furnas-dip 이득과 같은 물리** (단 *역학 대가* 추가): 3+10 µm bimodal NCA → 펠릿
    **0.74→0.68 mm**(패킹↑·두께↓)·**부피로딩 1.1×**·R_ele *크게 낮음*(큰 입자 전자 percolation) = 우리 "bimodal
    porosity↓·전자망↑"과 정합.  ★ **그러나** 큰 10 µm 입자 사이클 균열로 **유지 47.7 %(bimodal) vs 67.3 %(단봉)
    @100 cyc** → 우리 dip/packing 작업이 *순이득*으로만 보던 bimodal에 **"큰 입자 균열 리스크"** caveat 추가 근거
    ("toughened" = 랩 목표가 *균열 억제*).  ⚠ 단 **압밀 porosity 미보고**(펠릿 *두께*만) → 우리 DEM 15.6 %·Minnmann
    14 %·Doux 18 %와 **직접 비교 금지**.
  - **E_LPSCl = 22.1 GPa**(FEM) = **Bazzoun 2026(22.1) ∩ 우리 real-bulk ~24** → SE-모듈러스 앵커 *3중 확인*(우리
    E_eff 1.35/1.53는 그 연화 프록시).  **E_NCA = 175 GPa** ≠ 우리 NMC811 140 → CAM 모듈러스 옵션 재고(아래 §C/§F).
  - **가압 응력 ≪ 확산 응력 (맥락 분리 필수):** 그들 FEM = 가압 응력(stack 200/fab 400 MPa, *수백 MPa*) ≪ Li
    deintercalation 확산-유발 응력(*최대 GPa*) → **사이클 균열에 가압 기여 미미**.  ⚠ 이는 *사이클 균열* 맥락 한정 —
    우리 *압밀 porosity/Heckel*에서는 압력이 주역(제조 300 MPa, P_y 138).  "압력 기여 미미"를 우리 압밀 결론으로
    전이 금지.  같은 그룹이 **fab 400 / operating 200 MPa 명시 분리** = Doux/Lee2025 "제조≠작동"과 합류(단 operating
    200은 Doux 최적 5보다 높은 고압 운용).

- **📌 Li(Yang) 2026 ECER 리뷰원고(심사중, `papers/li2026_sulfide_stability_review_ecer.md`) — 압밀 전제·압력 3축의 리뷰급 종합**:
  - **냉간압밀 전제 문장**: "sulfide SEs **densify under conventional pressure conditions** → 양·음극과 양호한 고-고 접촉"
    ↔ oxide는 >1000 °C 소결 — 우리 300 MPa cold-press DEM+MPM 파이프라인 전체의 전제를 리뷰가 명문화 (§2.3).
  - ★ **압력의 3축 등장** (우리 fab-vs-operating 구분의 확장판): ① 압밀축 — 압력↑ → porosity↓·CAM-SE 실접촉면적↑ →
    R_ct+R_bulk 동시↓, **단 과압 → tortuosity↑·이방 접촉구조**(가압방향 접촉↑ ↔ 측방 pore-지배 약접촉 잔존)[151 Sakka
    JMCA 2022 → 1 차 카드 `sakka2022_operando_xct_pressure_porosity_tortuosity_anisotropy_ncm111_lgps`] = 우리 DEM 압력스윕·τ_Laplace 이방성 검증거리(신규); ② 열축 — **성형압↑ → 계면 치밀 비정질 P₂Sₓ층 in-situ
    형성 → 총발열 −40–50 %**[106–109] (압력-열안전 커플); ③ 작동압축(음극) — void 수축/안정/성장 상도(P 0–20 MPa ×
    i 0–40 mA/cm²)[189] + **Li 변형기구 지도 → CCD vs stack pressure 예측**[191] + "well-defined pressure window"
    (부족→void / 과압→GB Li 압입) = Doux2020 5 MPa 최적·Lee2025 2 MPa 합류.  미래방향 ③ "**저압/무가압 설계**"가
    리뷰의 결론 = 우리 300 MPa 압밀구조의 저압 unload 접촉/σ 유지율 시뮬이 정확히 그 요구.
    ↳ **[151] 원문 대조 (2026-11-12 · 1 차 카드 `sakka2022_…` §0-1)**: 재료 = **LGPS + LiNbO₃-NCM111 + AB** (LPSCl 아님) · 지름 1 mm 셀 **누른 채** CT (≈0.5 µm) 0 → 100 MPa — 복합 기공 44 → 23 % · 같은 셀 LGPS 층 53 → ≈5 % · NCM/LGPS 접촉 **분율** 75–78 → 83–84 % (50 MPa 에서 멈춤) · R_ct ×1/15 · '과압' = **100 MPa** 에서 **기하 경로 τ** (경로 ÷ 두께 · Z 방향 하나) 평균 3.83 → 5.38 (판독) · 이방 접촉은 **정성** (방향별 수치는 원문에 없음) · 'R_bulk' 는 원문 양이 아니다 (겉보기 전도도 +24 %) · ⇒ 견줄 자리는 τ_Laplace 이방성이 아니라 우리 τ_geo 의 압력 의존 · AM 표면 법선 방향별 SE 피복 (새 관측량).
  - 기계축 물성: **E 10–30 GPa·K_IC 0.2–0.4 MPa·m^½**(§C 참조) — porosity floor의 E-의존(우리 A축 논지)과 정합.
  - ⚠ 리뷰=2차출처·자체 데이터 0 — cite는 1차([151] = 카드 `sakka2022_operando_xct_pressure_porosity_tortuosity_anisotropy_ncm111_lgps`,[191] 등)로; porosity 절대값 없음(리뷰 — [151] 원문은 CT 분할 기공을 준다: LGPS 계 · ≤100 MPa · 진밀도 분모 없음)(우리 Minnmann/Doux/Sakuda 유지).

- **★ Luan 2025 AFM (`luan2025_graded_cathode_400whkg_pouch`) — 압력 층위는 완벽히 일치, 그런데 porosity 를 안 준다.**
  산업 파일럿(GRINM)이 **우리와 같은 소재계·같은 성형압**으로 4 mAh cm⁻² graded 양극과 5 Ah 파우치를 만들었다:
  **양극 성형 300 MPa (= 우리 production 과 동일)** · SE층 예압 100 · 셀 consolidation 200 ·
  **파우치 등방압(isostatic) 500 MPa 2 min** · **사이클 중 스택압 30 MPa**.
  ⇒ **fab-vs-operating 3종 압력 구분(Doux/Cronau/Minnmann)의 4번째 실물 사례**이고, 작동압 밴드에
  **30 MPa** 가 추가된다(Doux 5 최적 · Minnmann 40 측정 · Lee2025 2 · **Luan 30 운전**).
  - ⛔ **그런데 porosity·전극밀도·두께가 논문 어디에도 없다**(SI Fig S6b 가 단면 두께 그림이나 우리 SI PDF 미보유).
    같은 300 MPa·같은 소재인데 **우리 real_14 15.6 % 를 검증할 유일한 기회를 놓쳤다** → A축 정량대조 **불가**.
    **위시리스트: SI 원본 확보 시 Fig S6b 두께로 대조 성립.**
  - ⚠ **등방압 500 ≠ 단축 300.** 파우치 공정은 유체 등방압이라 편차응력 상태가 우리 단축 다이와 다르다 →
    **porosity·이방 tortuosity·접촉면적 전이 금지**(같은 MPa 라도 같은 압밀이 아니다).
  - ★ **DERIVED(ours) 두께 환산 — 우리 RVE 가 얇다**: 그들 4 mAh cm⁻² 는 (200 mAh g⁻¹, CAM 91.5 wt%,
    ρ_electrode 3.2–3.4 g cm⁻³ **ASSUMED**) ⇒ **≈65–70 µm**. 우리 real_14 는 **30.3 µm ≈ 1.6–2 mAh cm⁻²**.
    그리고 그들 Fig 2d 는 **1 mAh cm⁻² 에선 CAM 95 % 도 멀쩡**하다고 한다 ⇒ **우리 production RVE 두께대는
    구배 효과가 거의 안 나타나는 영역**이다. Phase-5 층상 케이스는 **두께 2–2.5×** 로 키워야 신호가 난다
    (⚠ MPM 격자 부담 + `d_h/dx ≳ 3.5` 규칙 재점검 동반).

- **★★ [Zhang23] (Joule 2023, `papers/zhang2023_pfib_multiscale_imaging_4d_thick_cathode.md`) — 압밀이 균열의 주범이라는 *3D 실측***
  (⚠⚠ **액체 전해질 LIB**. chemistry 게이트 = liquid → **FORM·METHOD-ONLY**. AM 만 NMC811 로 우리와 동일):
  - ★★ **압연 균열 vs 사이클 균열의 크기 분리 (우리가 못 재던 값)**: PFIB-SEM 3D 로 **원(raw) NMC811 분말
    0.12 % → 압연된 pristine 전극 7.13 %** (균열 부피 / 이차입자 부피). 15 사이클 후는 **7.77 %(+9 % 상대,
    4.4 V) / 8.85 %(+24 %, 4.7 V)** 에 그친다. ⇒ **균열의 지배적 기여자는 사이클이 아니라 압밀(압연)이다** —
    **우리가 이미 모델링하는 단계**가 열화의 최대 원천임을 실측이 말해 준다. 우리 Auerbach fracture ·
    MPM crack-void 스캐폴드의 **방향·순서 검증 표적**.
    ⚠ **절대치 인용 금지 3가지**: (a) **압연압 미보고**(우리 300 MPa 단축 냉간가압과 같은 상태인지 불명),
    (b) **주변 매질이 CBD/공극**(우리는 SE 분말이 하중을 나눠 받는다 = AM 차폐 구조가 다름),
    (c) **n=1, error bar 없음, 15 사이클로 짧음**. ⇒ 쓸 것은 **"압연 ≫ 사이클" 이라는 순서와 ×59 자릿수**뿐.
  - ⚠ **porosity 는 부호가 반대다** — 그들 **29 %(세그멘테이션) / 25 %(Methods)** 는 **설계 목표**(전해액 통로)이고,
    같은 값이 황화물 ASSB(우리 7.4–15.6 %)에서는 **실패**다. 우리 코퍼스 상단(32.8 %)이 그들 값을 포함하지만
    **"같은 수, 반대 의미"** 로만 기록할 것. **압밀곡선·Heckel 대조 대상 아님**(그들에게 압밀 모델 자체가 없다).
  - ★ **두께방향 비균질이 실재한다는 실측**(Fig 1D): CBD 는 평탄한데 **NMC 부피분율이 집전체로부터 ~45–55 µm
    구간에서 48–50 %로 함몰**하고 pore 가 35–40 %로 상승. ⇒ 우리 **graded-z(백로그 A7)·Phase-5 층상**의
    "제조가 만드는 비균질" 전제에 대한 **외부 실측 지지**(정성).
  - **두께·면용량 접점**: 그들 **80–85 µm / 6 mAh cm⁻² / 30 mg cm⁻² / 비활성 5 wt%**. **우리 6 mAh 트랙
    (111–116 µm, RVE 50×50 µm, 300 MPa, AM:SE ≈ 81.6:18.4 wt%)과 면용량이 정확히 같다** — 같은 면용량에서
    우리가 더 두꺼운 것은 **SE 가 부피를 먹기 때문**이지 설계 열위가 아니다(원고에서 반드시 이렇게 쓸 것).
  - ⚠ **그들 "두께 임계 ≈ 240 µm"(−30 % 용량 @C/3, Fig S9)는 전이 금지** — 기전이 **액체 전해질의 농도구배**다.
    황화물은 단일이온 전도체라 그 항이 없고 한계는 **퍼콜레이션**이다. **개념(임계가 존재한다)만** 전이,
    **값과 기전은 우리가 따로 내야 한다.** ★ 부수적으로 이 그림이 방법론 논거를 준다 — 이미징-우선 논문조차
    **두께를 설계변수로 삼는 순간 실측을 버리고 확률생성 전극으로 갈아탔다**(§F 참조).

- **★★ Alabdali 2023 (`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`, JPS 580, 233427) — Weitze 의 *선행편*.
  같은 그룹·같은 습식 사슬의 1호(구형 AM, LAMMPS CGMD)이고, 압밀 축은 Weitze 보다도 더 비어 있다.**
  - **ε–압연도 3점 (fig-label)**: **35 %(0 %) / 21 %(25 %) / 15 %(50 %)**, 두께 **46 → 23 µm**(Fig 1).
    ⚠ 같은 논문 Fig 3a/3b 의 프로파일 종단은 **≈63 → ≈30 µm** 로 **1.37배 다르고 논문이 설명하지 않는다**
    → 두께 인용 시 **어느 그림 기준인지 명시**.
  - ⚠⚠ **압력·평판 하강속도가 어디에도 없다** (Weitze 와 같은 결함이되 **더 심하다** — Weitze 는 springback 이라도 낸다).
    ⇒ **Heckel/P_y 대조 원천 불가**.  우리 300 MPa·P_y=138·H_AM 축은 **이 계열 2편 전체에 대해 독립 우위**.
  - ⚠ **ε_cal 15 % ↔ 우리 real_14 15.6 % 는 "우연"으로 취급**: (i) 압력 미상 (ii) CBD 가 3.4 wt% 로 **≈20 vol%**
    를 먹는 다른 고체 조성 (iii) porosity 정의 미보고(우리 **ε_sphere 아님**) (iv) 그들 값은 **CBD 나노공극 제외**
    인데 실험 대조(≈50 %)는 **CBD 를 50 % 나노공극으로 치는 다른 규약**에서 한다(=한 표에 넣지 말 것).
  - ★★ **재료 강성이 *아예* 없다** (Weitze 는 JKR E=135 GPa 라도 준다).  유일한 강성 = GH `k_n`,
    **DERIVED(ours)** 단위환산 `1 pg µm⁻¹ µs⁻² = 1 kPa` ⇒ **건조 k_n = 1.0×10⁵ Pa**; `k_n≡(4/3)E*` 로 읽으면
    **E\* ≈ 7.5×10⁴ Pa** = 우리 E_eff **1.35 GPa 의 1/13,500**, 실물 LPSCl 22–24 GPa 의 **~1/2×10⁵**.
    게다가 건조 AM(d=10 µm) LJ 우물 **ε = 1 pJ = 2.4×10⁸ kT** 라 **법선 반발의 주역은 Hertz 가 아니라 LJ 로 보인다**
    (자릿수 논증, ours — 논문은 이 분해를 안 한다).  ⇒ **Varkey(halide E 10.58 → floor 21/37 %) 식 E→floor
    사다리에 이 논문을 얹지 말 것.**
  - ★ **"고체다움"의 표현이 우리와 종류가 다르다 — 연화(softening)가 아니라 *단계별 FF 재파라미터화*.**
    슬러리→건조에서 **LJ 우물 ×19–455 · k_n ×1000 · 마찰 X_µ 0.016→12.5(×780)**.  우리 규약은 실제 E 를
    **명시하고 배수로 낮춰(18×) 감사 가능**한데, 그들은 **참조 물성이 없어 감사 자체가 불가능**하다.
    ⚠ 공정하게: 젖은 슬러리와 마른 전극을 **다른 FF 로 표현하는 것 자체는 물리적으로 타당**하고, **그 단계 전이는
    우리가 갖고 있지 않다**.

- **★★★ Coetzee 2017 (Powder Technol. 310, 104–142, `papers/coetzee2017_dem_calibration_review.md`) —
  "E_eff = 1.35 GPa 18× 연화가 정당한 방법론인가"에 대한 *방법론 정본*.  A 축에 붙이는 이유: porosity floor
  논쟁의 근거가 되는 그 E_eff 를 **어떻게 정했느냐**가 여기서 판정되기 때문.**
  (⚠ 배터리 무관 — 파쇄암·모래·곡물·유리구슬의 **저응력 벌크 핸들링** 리뷰.  `Heckel` 0회, `plastic` **1회**.
   **방법론만 전이, 파라미터·가드레일 전이 금지.**)
  - **① 벌크 역보정은 표준이다 — 이 축의 헤드라인.**  리뷰는 두 학파를 명명하고
    (**Direct Measuring** vs **Bulk Calibration**), 역보정을 *"a calibration approach in the **true sense of
    the word**"*(p.106) · *"**by far the most popular** approach"*(p.138) 로 규정한다.  결정적 문장(§9 p.138):
    *"the particle **shape can be simplified** and **assumptions in terms of the contact model can be made**.
    The calibration process will then **reduce the effect that these simplifications … might have** on the bulk
    behaviour since **the other parameters will compensate for it.**"*
    ⇒ **우리 18× 연화의 인식론(frame[2]: "결손 럼핑 프록시")을 문헌 규범으로 뒷받침하는 유일한 카드.**
  - **② 직접 측정은 우리 입경대에서 원리적으로 불가.**  리뷰: 직접측정 시도는 전부 *"**millimetre and above**
    size range"*(p.106), 최소 사례가 **500 µm** 입자의 접촉 마찰[218](p.134).  우리 LPSCl SE ≈ **직경 1–3 µm**
    = **2–3 자릿수 아래** ⇒ *"the Direct Measuring Approach is not available at our particle scale"* 는
    **인용으로 방어되는 문장**.
  - **③ 우리 시험 종류가 리뷰의 표준 목록 안에 있다.**  Table 1 (p.124) `Uniaxial compression test (bulk
    stiffness)` + Table 3 (p.137) `Confined bulk stiffness (**oedometer**)` — **그 행에서 관계가 조사된 유일한
    파라미터가 접촉강성**.  이유(§5.5 p.131): *"the confined uniaxial compression test was **only** influenced
    by the particle stiffness while the particle-particle friction coefficient had **no significant effect**"*
    ⇒ **구속 단축압축 = 강성을 고립시키는 시험**.  우리 300 MPa 냉간압축이 정확히 이 칸.
  - **④ 강성 낮추기의 두 갈래를 절대 섞지 말 것 (인용 규율).**
    · **(a) 보정**: 측정된 벌크응답에 맞춰 강성을 정함 (Table 1 의 8개 시험족).  ← **우리는 여기.**
    · **(b) 속도**: 타임스텝을 키우려 강성 감소 (§7 p.135–136).  정당성 조건 = **"벌크가 안 변할 것"**.
      실측 폭: Hart ÷100(÷1000까지 무해) · Goetsch ÷21(더 줄이면 유량 변화) · Yan **E 0.02→200 GPa 거시량 무영향** ·
      Xu **70 MPa vs 70 GPa, 배출률 편차 2.7 %·계산 31.6×** · Chung&Ooi ÷10⁴ (평균력 무영향, **힘 요동만 감소**).
      가드레일: Cleary **0.1–0.5 %** · Paulick **≤ 반지름의 1 %** · Höhner **≤4 %**(그 계 한정).
    ⚠ **(b)의 가드레일로 우리를 방어해도, 그것으로 우리를 재도 안 된다** — 우리는 벌크가 *바뀌기를* 원해서 낮췄다.
    다만 **사실 고지**: 우리 pure-SE ⟨δ⟩ ≈ **직경의 11–12 % = 반지름의 22–24 %** → Paulick 기준의 **~22×**.
    (그 영역에서 ε_sphere↔ε_union 규약차가 커진다 — 우리 실측 **1.251 %p**.  porosity 규약 명시 필수.)
  - **⑤ "밀할수록 강성이 더 중요하다" — Paulick [235] (p.136)**: *"the **denser** the system, the **more
    important** the stiffness value becomes"* + **접촉강성↔벌크강성 선형**(Lommen [81] 구속압축에서도 확인).
    ⇒ 300 MPa 로 잼된 침대에서 **E 는 최대 민감 레버**라는 방향이 전이되고, **우리 MPM 의 "E 가 지배 레버,
    σ_y 아님"** 관측과 부호가 같다.
  - **⑥ 연화의 *방향*에 문헌 기전이 하나 있다.**  §8 (p.136) **Van Lew et al. [236]** ·
    **Molenda [230]**(μ 분포 → 더 무른 응답, **배수 미보고**).
    ⚠⚠ **2026-08-25 정정 — Van Lew 1차 출처를 열어 확인했다.  옛 서술 4곳이 드리프트였다.**
    정정 전문 = **`papers/vanlew2015_modifying_youngs_modulus_distribution.md` §9-c** (요지):
    · ⛔ *"the sample with a **distribution** … showed a **softer response** … constant Young's modulus"* 는
      **Van Lew 원문에 없는 문장**이다 (Coetzee 의 패러프레이즈).  **Van Lew 직접인용 금지** —
      원문의 대응 문장은 *"beds with **smaller** Young's modulus … are more compliant"* = **평균** 얘기다.
    · ⛔ **"불균질 → 더 무름" 은 Van Lew 가 지지하지 않는다.**  그의 Set B 는 분포를 가지면서 **동시에 평균이
      1.84× 낮고**, **상수 Ē = 49 GPa 통제군이 없다** ⇒ 분포 효과와 평균 효과가 **원리적으로 분리 불가**.
      (거시 변형비 **1.37×** 는 순수 평균-E Hertz 예측 **1.50×** 와 **모순이 없다** = 분포 고유효과 증거 0.)
    · ⚠ **"세라믹 펠릿 42개"** → 측정 대상은 **pebble(구)** 이고 **pellet 은 문헌 기준값(E_bulk)의 형태**다(뒤바뀜);
      **42 = Li₂TiO₃ 배치**(그림에 나온 것)이고 **DEM 에 들어간 것은 Li₄SiO₄ 31개**(그 분포는 **미게재**).
    · ⚠ **"Weibull"** 은 맞지만 **Fig 2b 부캡션 딱 1회 · 모수 0개**이고, **본문은 "discrete/experimental",
      Fig 4 캡션은 "Gaussian"** = **한 논문이 세 이름** ⇒ 단정 인용 금지.
    · ⚠ **"파단 입자 비율도 낮아짐"** 은 **원문 자신의 과장**이다 — Table 1 의 짝 3쌍 중
      **1쌍(A.1 = 0.3 vs B.1 = 0.6)이 반대**인데 Abstract 는 *"in all cases"* 라고 쓴다.
    · ★ **"배수 n/a" 는 상향 정정된다** — Van Lew 는 **90 GPa 와 49 GPa 를 둘 다 stated 로** 주므로
      **평균 연화 = 1.84× (κ̄ = 0.544)** 가 산술로 나오고, 변형 **1.9 → 2.6 %** 도 stated 다.
    ⇒ **인용 가능한 명제가 바뀐다**: ~~"불균질 → 무름"~~ → **"실측된 개별 입자의 겉보기 E 가 소결 벌크
      문헌값보다 낮다 (κ̄ ≈ 0.54, 배치 내 산포 ~7× digitized)"**.  **이쪽이 더 강하고 더 방어된다.**
    ⛔ **배수(18×)를 이 문헌으로 정당화 금지 — 이유가 바뀌었다**: 미보고라서가 아니라 **보고된 값이
      1.84× 로 우리 18× 의 1/10 이기 때문**이다.
    ★ **대신 얻은 것 = 18× 의 분해 서술**: `E_eff = E_bulk × κ_material × κ_model` —
      κ_material(=실측 대상, 세라믹계에서 **0.4–0.55**) 은 **다른 계에서 측정된 실재 현상**이고,
      κ_model 은 **재배열·GB 슬라이딩·미세파쇄 럼핑**(frame[2])이라는 **이름 붙은 잔차**다.
      ⇒ *"설명 없는 18×"* → *"측정 가능한 한 조각 + 명명된 나머지"*.  **방어 등급이 다르다.**
  - **⑦ 응력 규칙 — 우리에게 유리하고 동시에 불리하다.**  리뷰는 응용 응력의 수치를 **거의 명시하지 않는다**
    (`kPa` 유효 0회; "<10 kPa" 는 **논문 stated 가 아니라 우리 추론**).  대신 **응력 의존을 두 번 규정**:
    Li [189] (p.129) *"the parameter and property values are **stress dependent** and the stress levels used
    in the calibration experiment should be **carefully selected**"* · Franco [196] (p.130) *"perform the shear
    tests … **in the range of normal stresses expected in the final application**"*.
    ✅ 우리는 **300 에서 보정 → 300 에서 사용** = 규칙 충족.  ⚠ 그러나 **100/200/600 MPa 로 쓰는 것은 외삽**
    → Heckel 4압력을 **적합이 아니라 예측 정확도**로 보고해야 방어된다 (§F 신설 항목 참조).
  - ⛔ **넘지 말 것**: *"Coetzee 가 우리 18× 를 승인한다"* (강성을 **치밀화 목표**에 맞춘 사례는 리뷰에 **0건**) ·
    *"리뷰가 Heckel 을 표준 시험으로 든다"* (`Heckel` **0회**) · 리뷰 안의 **μ·E·COR 수치를 우리 표로 옮기는 것**.

- **★★★ Van Lew 2015 (Fusion Eng. Des. 98–99, 1893, `papers/vanlew2015_modifying_youngs_modulus_distribution.md`) —
  위 ⑥ 의 1차 출처.  "E_eff 의 출처가 있나" 에 대해 *방향은 주고 크기는 뺏는* 카드.**
  (⚠ **소재 = 핵융합 블랭킷 세라믹 breeder pebble Li₄SiO₄ / Li₂TiO₃**, 황화물 무관 · **압력 6 MPa**(우리 300 의 1/50) ·
   **porosity·Heckel 0회** ⇒ **절차와 방향만** 전이, 절대값·배수 전이 **전면 금지**.)
  - **① 이 논문이 실제로 확립한 것** — "분포가 무르게 한다" 가 아니라 **"입자를 낱개로 재보니 소결 벌크
    문헌값보다 무르다"** 다.  pebble **73개**(Li₄SiO₄ 31 + Li₂TiO₃ 42)를 앤빌 사이에서 압쇄해 Hertz 식
    `F = (1/3)E*√(d_p s³)` 을 역으로 피팅, **입자마다** 겉보기 E 를 뽑고 `κ = E_peb/E_bulk` 를 정의한다.
    · **κ̄ = 49/90 = 0.544 ⇒ 평균 연화 1.84×** (둘 다 stated 수치의 산술).
    · **배치 내 산포 κ ≈ 0.14 → 1.0 = E 로 ~7×** (Fig 2b digitized, TREND only, Li₂TiO₃ 한정).
    ⇒ ★ **"단일 E 는 이미 분포의 mean-field 붕괴"** 라는 우리 3층 보고 규약(real / DEM-eff / MPM)이
    **실측으로 뒷받침**된다.  Coetzee §1(*"DEM 입력 E 는 물성이 아니라 모델 파라미터"*)의 실측판.
  - **② 우리 18× 에 대한 판정 — 방향 ✅ / 크기 ⛔ / 범주 ⚠.**
    · 방향: 지지.  · 크기: **1.84× 는 18× 의 1/10**, 배치 내 **최연약 개체(~7×)로도 2.6배 부족**.
    · ⚠⚠ **범주가 다르다**: 그들 κ = **실제 입자가 실제로 무름**(내부 기공·미세결함 → 겉보기 탄성률 하락)
      = **물성 측정**.  우리 18× = **강체구 DEM 이 못 하는 재배열/GB-slide/미세파쇄의 럼핑**
      = **모델 결손 보상**(frame[2]).  **같은 숫자축이라도 같은 양이 아니다 — 한 표에 나란히 놓지 말 것.**
  - **③ ★ 그래서 얻는 것 = 18× 의 분해.**  `E_eff = E_bulk × κ_material × κ_model`.
    κ_material 이 **0 이 아니고 세라믹계에서 0.4–0.55** 라는 것이 이 논문의 기여다.
    ⇒ 원고 서술을 *"24 → 1.35, 18× 연화"* 에서 *"측정 가능한 물성 조각 × 명명된 모델 잔차"* 로 바꿀 수 있다.
    ⛔ **경계선**: 1.84× 라는 *배수* 를 LPSCl 에 옮겨 적지 말 것 — **존재와 방향만**.
  - **④ 그들 길(실측 → E)로 갈아탈 수 있나? ⛔ 드롭-인 불가, 이유 3개.**
    · **영역**: 그들 절차는 **탄성 Hertz 에서만** 정의된다.  Eq.(2) 대수에서 `s = 2δ` 가 확정되므로 그들의
      실측 겹침은 **δ/d ≤ 1.7 %**(양 배치 동일) — 우리 pure-SE `⟨δ⟩ = 직경의 11–12 %` 의 **1/7**.
      우리는 그들 검증구간 **밖**에서, 게다가 **소성**으로 돈다.
    · **크기**: Coetzee 는 직접측정을 *"millimetre and above"*(최소 500 µm)로 기록하는데
      ★ **Van Lew 의 0.5 mm pebble 이 정확히 그 하한을 실증한다** ⇒ *"the Direct Measuring Approach is not
      available at our particle scale"*(우리 1–3 µm = **2–3 자릿수 아래**)가 **리뷰 + 1차 사례 두 겹**으로 방어된다.
    · **검증**: ⛔ **그들 침대는 어떤 실험과도 대조되지 않았다** — 논문이 자인
      (*"A pebble bed geometry more directly comparable to oedometric compression experiments **should be used
      to allow direct comparison and validation**"*).  ⇒ 갈아타면 **보정을 잃고 검증을 못 얻는 교환**이다.
    ⇒ **쓸 자리는 대체가 아니라 분해.**  필요 측정 목록(우리 보유 여부는 미판정) = 카드 §9-b 표:
      LPSCl **단일입자 압축 F–δ ≥30개** · 개별 직경 · **압자 E·ν 명시**(Van Lew 의 결함을 반복하지 말 것) ·
      ν_SE(우리 DFT 0.360 ✅) · E_bulk 기준(우리 DFT E_VRH 22.06 ✅ — **Van Lew 가 못 한 출처 명시를 우리는 한다**) ·
      **소성까지 가는 시험**(탄성 Hertz 피팅 대신 Zunker MDR 계열 접촉모델 피팅).
  - **⑤ ⚠ 이 논문 자체의 결함이 많다 — 인용 전 카드 §12 (15개 목록) 필독.**  특히:
    **Abstract 의 *"in all cases … fewer predicted crushed pebbles"* 가 자기 Table 1 에 반증**(A.1 0.3 < B.1 0.6,
    독립 추출기 2개로 확인) · **상수 Ē 통제군 부재** · **분포 이름이 셋(discrete/Weibull/Gaussian), 모수 0개** ·
    **DEM 이 쓴 Li₄SiO₄ 분포는 미게재** · **ν·앤빌 E 미보고 ⇒ κ 재현 불가** · **DEM 코드명 없음** ·
    **침대 기하가 산술 모순**(8000 입자 / 40×30×20 R_p³ ⇒ φ = **1.40 > 1**) · **시드 1개, 오차막대 0** ·
    **침대 검증 0** · **습도 비제어인데 κ 산포를 전적으로 "미세구조"에 귀속**(리튬 세라믹 = 흡습성).
  - **⑥ 이 논문이 A 축(압밀/porosity)에 주는 데이터: 없다.**  `porosity`·`Heckel`·상대밀도 **0회**,
    압력 **6 MPa 단일점**, 침대 기하 모순으로 **packing fraction 재구성조차 불가**.
    ⇒ *"E-강성이 porosity floor 를 정한다"* 축의 정량은 계속 **Varkey(halide E 10.58 → floor 21/37 %)** 가 소유한다.
    여기 있는 것은 **E 를 어떻게 정하느냐의 방법론**뿐이다.

- **★★★ Zunker & Kamrin 3부작 (2026-08-25 신설) — 우리 18× 연화의 가장 강한 반례 후보**
  (digest `papers/zunker2024_mdr_contact_model_partI.md` · `papers/zunker2024_bulk_elastic_partII.md` ·
  `papers/zunker2025_dem_large_deformation_compaction.md`.  ⚠ **소재 = 제약 부형제 MCC(Avicel PH102)**,
  황화물 아님 — **방법·무차원군·판정만** 전이, 절대값 전이 금지):
  - **판정 요지**: 접촉 **LAW 자체**는 재료별 보정이 **0** 이다 (피팅 = 정규화 경화곡선 상수 2개
    `p̄/Y = 1.75·exp(−4.4 δ/R) + 1`, **전 재료 공통**).  ⇒ **"E 를 18× 낮추지 않고 실제 물성으로 대변형
    압밀"이 실제로 성립한다.**  ⚠ 단 **DEM 전체를 돌리려면 자유변수가 6–8개** (Y 피팅 · **ψ_b 0.08→0.5
    튜닝** · µ_t 0.7 · µ_t,wall 0.1 · µ_roll 0.6 · t_p 50 · 겹침캡 0.75 · CoR) → **"무보정" 인용 금지.**
    ★ 정확한 대비 = **"우리는 자유변수가 적지만 하나가 물성을 18× 왜곡한다 / 그들은 더 많지만 어느 것도
    물성을 왜곡하지 않는다"** — 이 축에서 **우리가 불리하다.**
  - ★★ **구조적 이유 (인용 가능)**: 완전소성 접촉력은 `F ≈ p_Y(δ)·A_geo(δ)` 로 **E 가 들어가지 않는다.**
    항복캡 없는 선형 접촉은 `F ∝ E·δ` 라 **E 를 낮추는 것 외에 δ 를 키울 방법이 없다.**
    ⇒ **18× 연화 = 빠진 항복캡의 대역(surrogate)** 이 가장 절약적인 설명이 된다 (frame[2] 서사 정정 필요).
  - ★ **우리 접촉은 이미 항복점을 한참 지났다 (DERIVED — Zunker eq.(41) 을 LPSCl 로 평가)**:
    E = 22.1, ν = 0.37 → E*_c = 12.80 GPa.  구-구 환산 항복겹침 `δ_Y/R = 0.13 / 1.12 / 4.12 %`
    (σ_y = 0.05 / 0.15 / 0.30 GPa).  우리 실측 **composite 14.8 % · pure-SE 22 %**
    ⇒ **3.6×–169× 초과, σ_y = 0.15 기준 13× 초과.**  ⛔ 우리 계산 — 논문 수치로 인용 금지.
  - ⚠ **그래도 "연화가 틀렸다"로 못 가는 이유 3가지**: ① **우리 MPM 은 항복캡(J2, σ_y 0.15–0.30)을 갖고도
    연화가 필요했다** (E=24 → 33–38 % porosity); ② **Zunker 3편 어디에도 porosity/상대밀도 수치가 0개** —
    검증 타깃이 **σ_axial(ε)·σ_radial(ε)** 이지 porosity(P) 가 아니다.  "연화 없이 실험 porosity 도달"은
    **아무도 보이지 않았다**; ③ MCC(연성 유기물, 파쇄 없음) ≠ LPSCl(취성, >3 µm 파쇄 — Fan 2026 §3.5)이고
    **이 모델에 파쇄가 없다.**
  - **압력은 우리 영역에 닿는다**: tableting 최대 축응력 **240 MPa** (우리 300 · Doux 370 · Minnmann 380 계열),
    최대 반경응력 **147 MPa**(측압비 0.61, DERIVED), **잔류 반경응력 15 MPa**, 배출 1.2(exp)/1.5(sim) MPa,
    탄성회복 축변형 0.08(압축체 높이 대비 13.1 %, DERIVED).  ⇒ **porosity 는 비교 불가, 압력만 대응.**
  - ★ **초기 패킹은 우리와 같은 bottom-up** — die fill(20,000 입자 삽입 + 중력침전) → 압축 → 해제 → 배출.
    **XCT 수입은 세 논문 어디에도 없다** ⇒ `positioning_vs_geodict.md` 의 생성 vs 재구성 축에서 **우리 편.**
  - ★★ **결정 실험 (미실행, 최우선)**: 그들 LAMMPS 브랜치(`github.com/willzunker/lammps`, `mdr` 브랜치,
    commit `c6159505`, GPL v2)로 **pure-LPSCl** 을 실제 물성(E 22.1 · ν 0.37 · σ_y {0.05, 0.15, 0.30} ·
    **κ = 우리 DFT B₀ 26.23**)으로 **100/200/300/600 MPa** 압밀 → **연화 없이 Minnmann 10 % @300 이 나오나.**
    단일재료라 그들 미해결 제약(2상 불가)에 안 걸린다.  판정선은 카드 ③ §12-① 에 등록.
    ⚠ 비용 (DERIVED): 그들 규칙 `Δt = 0.35√(m/k)`, `k = κ·R_min` → 우리 SE 는 **Δt ≈ 9×10⁻¹¹ s**;
    실제 E 로 가면 Rayleigh 스케일로 **스텝 수 4배**.
  - ▶ **2026-11-12 출판본 정정 (Powder Technol. 459 (2025) 120972 · 카드 ③ §0-P · 위의 08-25 값은 프리프린트 기록으로 그대로 둔다)**:
    ① 실험 = 상대밀도 0.85 · 0.99 **두 시험** — 축 정점 **96.5 · 297.5 MPa** · 반경 정점 42.5 · 176 MPa · 잔류 반경 **11.5 · 31 MPa** ·
    제하 끝 RD 0.82 · 0.95 (p.10).  위의 240 · 147 · 15 · 1.2/1.5 MPa · 축변형 0.4 · 13.1 % 는 **출판본에 없다**.
    ② **상대밀도를 보고한다** (진밀도 기준 · 입자 안 기공 포함 · 시작 실험 0.34 ↔ LAMMPS ≈0.50 [판독]) — *"상대밀도 수치 0개"* 는
    출판본에 대해 거짓 · 재료 · 기준이 달라 **절대값 전이 불가는 그대로**.
    ③ 표 1 = E 8 GPa · ν 0.3 · Y 77 MPa (맞춤) · Δγ 900 J/m² · **ψb 0.125** (튜닝 · Part II 0.08 의 1.56 배) · µt 0.3 · µroll 1.0 ·
    법선 점성 감쇠 ηn · xγ,t 1.0 · **10,000 입자** (R 139–160 µm) · Δt = 0.08√(m/k) = 1.1×10⁻⁸ s · 겹침 상한 0.95
    → 같은 규칙으로 우리 SE Δt ≈ **2.0×10⁻¹¹ s** [카드 산술] · E/Y 103.9 (Part I 검증 범위 안).
    ④ 코드 = **LAMMPS 본 저장소 develop 가지** (§2.3 — 포크 · 커밋 · 라이선스 표기 없음).
    ⑤ LAMMPS 는 RD 0.8 위 축응력 과소 (가압 포락선 비 최저 0.74 @ RD ≈0.93) · 반경은 최고 +23 % · 잔류 반경 +16 % (0.99) /
    +81 % (0.85) [판독 · 카드 §3-5] — 저자: 벌크 전이가 날카롭다 (각주 7).
    ⑥ ⛔ 위 '결정 실험' 의 *"Minnmann 10 % @300"* 은 정본 `CL-94` 로 **출처 철회** (외부 앵커 아님) — 판정 기준은 랩 표준
    순수 SE 기공률 10–13 % · 진밀도 1.64 g/cm³ 로 다시 적는다.

- **★★★ Gonzalez & Cuitiño 2012 (`gonzalez2012_nonlocal_contact_confined_granular`, JMPS 60, 333–350) —
  "접촉은 독립" 가정을 깨는 *비국소(nonlocal)* 탄성 정식화. ⚠ 우리 연화와 *부호가 반대*다.**
  - **무엇**: `P(g) = n_H (g + g_NL)^{3/2}`, `g_NL = Σ_i w(P_i, θ_i)` — 한 입자에 걸린 **다른 모든 접촉력**이
    이 접촉면에 유발하는 메조 변형을 **중첩원리**로 더한다. **자유 파라미터 0** (E·ν·R·접촉각만),
    `g_NL → 0` 이면 **정확히 Hertz**. Tatara 1989 고무구 실험 + 자체 FEM(324k 요소) + Zhupanska 정해로 검증.
  - ⚠⚠ **부호 판정 (우리에게 불리)**: 이 항은 접촉을 **더 뻣뻣하게** 만든다 (Fig 4 캡션 *"behave **stiffer**
    than Hertz"*, 식 12 의 고차항이 전부 양, 모든 Δ > 0). 우리 18× 연화는 **더 무르게** 만드는 처방이다.
    ⇒ **연화의 대체재가 아니다.** 이 물리를 넣으면 **연화를 더 해야 한다** — 우리 유도로
    ε ≈ 11 %·ν 0.37 에서 Δ ≈ 23 %(하한) → E_eff 1.35 → ~1.10 GPa, lumping 17.8× → **~22×**.
    ⇒ 원고 문장: **"18× 는 비국소 결합을 무시한 *하한*"** (방어가 약해지는 게 아니라 강해진다).
  - ★★ **독립 수렴 — 같은 날 정본에 올라온 `papers/giannis2021_stress_based_multicontact_dem.md` §7-3/§7-4 가
    완전히 다른 정식화(응력기반 MC-stress)로 같은 결론에 도달**: *"연화가 줄지 않고 **늘어난다** —
    18× → **20–55×**(pure-SE) / **18–24×**(복합)"*.  내 추정(**pure-SE ~22×**)이 그 밴드 **하단**에 든다
    (당연 — 이 논문은 **prefactor 가 없어** 크기를 키울 자유도가 없고, 그들 밴드 폭은 **β 1.65–5.17 의 폭**이다).
    ⇒ ★ **"18× 는 하한" 이 단일 문헌 의존이 아니다.** 원고에서 **두 카드를 함께 인용**할 것.
  - ⚠ **우리 기존 문서의 부호 오류를 정정할 것** (두 카드가 **독립적으로 같은 정정**을 요구):
    `elasto_plastic_feasibility.md` §1 경로 B · §3 표 3행 · CLAUDE.md Varkey 절이 multi-contact 를
    *"치밀영역 **과강성** — 18× 연화가 노리는 증상의 물리적 대안"* 이라 적었는데,
    같은 문서가 인용하는 Varkey SI 증거는 *"Thornton–Ning 단독은 고변위서 FEM 을 **UNDER**-predict"* 다
    (⇒ `varkey2026_*` 카드는 **본문 표와 SI 절이 서로 모순**이었다).
    **두 결함은 다른 것**이다 — TN **소성분기의 under-stiffness**(→ multi-contact 로 올림) ≠ 탄성 Hertz 의
    **과강성**(→ 연화로 내림). ⇒ 처방표에 **부호 열**을 넣어 다시 쓸 것.
  - ⚠ **열린 규약 항목 (두 카드가 같은 가정을 공유 → 틀리면 둘 다 틀린다)**: 복합 침대의 ε 를
    `giannis2021_*` 는 CLAUDE.md 의 "overlap 1.75 %" 를 **δ/d = 0.0175** 로 읽고,
    같은 CLAUDE.md 의 `⟨δ⟩ = 0.0739 µm` ÷ SE 직경 ~1 µm 은 **δ/d ≈ 7 %** 를 준다 — **4배 차**.
    `overlap %` 가 **길이 규약인지 부피 규약인지 코드에서 확인**할 것.
  - ★ **E·크기 무관** (식 17/18 명시): `Δ = (K/2π)√ε + (7K²/24π²)ε`, `K=(3−2ν)/(1−ν)` — **ν 와 ε 에만** 의존.
    ⇒ 고무(E 1.85 MPa, R 1 cm) 결과를 **LPSCl(24 GPa, R 0.5 µm)로 옮길 수 있는 드문 문헌 자산**.
    우리 대입(**derived, 논문 표 아님**): ν 0.37 → Δ 6.1 / 14.7 / 21.9 % @ ε 1 / 5 / 10 %.
    ⚠ 절단급수라 **하한** (논문 §5 요약 2D·10 %·ν→½ = **40 %** vs 급수 25 %).
  - ★ **치밀영역에 닿는가 → 닿는다, 단 탄성이다.** BCC 다이 **2차 접촉 ρ_R 0.780**(Hertz 0.786) · **3차 0.96**;
    정수압 **2차 0.95** vs **Hertz 1.04(=물리적으로 불가능 → Hertz 는 2차 접촉을 아예 못 만든다)**.
    무질서 침대 Fig 19 축 범위 **ρ_R 0.4–0.9 · 0–600 MPa** = 우리 조건을 덮는다.
    ⇒ 우리 ρ_R≈0.85 는 **다이 2차 접촉 위·3차 아래**. **Heckel P_y=138 MPa 무릎의 새 해석 후보 =
    "2차 접촉 활성화"**(기존 후보 = 탄성→소성 전이). **두 후보 구분 = 설계 가치.**
  - ★ **다짐/압밀 국면 분리** (§4.2): **재배열 지배 구간에서는 Hertz 와 비국소가 같고**, 변형 지배 구간에서
    갈라진다. ⇒ 낮은 압력 결과는 접촉법칙 선택에 **둔감** = 우리 결론의 강건성 논거. 우리 다압력 런에
    **재배열 지표**를 붙여 국면 전이 압력을 표시할 것.
  - ⚠ **적용 한계 (초록·§1·§5 에서 3회 반복 명시)**: *"elastic spheres in the absence of gravitational forces,
    adhesion or friction"* — **소성·점착·마찰 전부 없음**, 정적 해석만, 실험은 **고무구 1개**,
    침대는 **유기 제약분말 유사**(E 7/19 GPa, 125 입자·실현 1개). **배터리 소재 0.**
    논문 §5 가 **탄소성·유한변형·bonding 을 미래 과제로 명시** ⇒ 우리 300 MPa 소성 압밀에 **직접 적용 불가**.
  - ★★ **3층 지도 판정 = 세 층 어디도 아니다 → 결합 축 신설.** 층 (1)(2)(3) 은 전부 *한 접촉 안*의
    이야기(pairwise-additive 유지)인데, 이 논문은 **접촉 ab 의 법칙이 다른 접촉들의 상태에 의존**하게 만들어
    **pairwise-additive 가정 자체를 깬다.** 논문 자신이 EAM 유비로 못 박는다(*"pairwise terms and **many-body
    terms**", Daw & Baskes 1984*).
    ★★ **정본 조율 — 같은 칸에 대한 제안이 이미 셋이다. 중복 신설 금지.**
    ① `papers/zunker2024_mdr_contact_model_partI.md` §7-1 = **층 (2.5) 다중이웃 결합** (*"이웃 접촉이 이 접촉을
    바꿈"*, 5층 표 1/2/**2.5**/**2.75**/3 안에 이미 행으로 존재) · ② `papers/giannis2021_*` §7-1 = **층 ① 축 B
    (binary → non-binary)** · ③ 이 카드 초안 = 축 (0).
    ⇒ **권고 = ①의 `층 (2.5) 다중이웃 결합` 을 정본 이름으로 채택**(가장 완비), ②의 3분류를 그 층의 **열**로,
    아래를 **행 목록**으로: `binary(Hertz·Luding=우리·TN·So) / **변위 기반 해석 비국소 — Gonzalez 2012
    (자유변수 0, O(n̄N_c))** / 변위 기반 MC-strain — Brodu 2015 (γ, O(C²)) / 응력 기반 MC-stress —
    Giannis 2021→Varkey 2026 (β) / 기하·부피보존 — Zunker 2024 I+II`.
    ★ **Zunker 표의 (2.5) 행에는 "해석적 탄성 비국소(자유변수 0)" 칸이 비어 있다 — 이 논문이 그 칸이다.**
    ★★ **그리고 이 논문은 Zunker 가 스스로 인정한 구멍에 정확히 들어간다**:
    `papers/zunker2024_bulk_elastic_partII.md` 가 *"**원거리(far-field) 응력 결합 미고려** — 저자가
    **Fig 5c 불일치의 원인**으로 명시하고 향후과제로 남김"*, *"양쪽 다 없음(Varkey 의 F_mc 가 이 자리를
    **평균장**으로 채움)"* 이라고 적는다.  ⇒ **그 자리를 평균장이 아니라 해석적으로 채우는 것이 이 논문**이다.
    **Zunker(소성 형상, 층 2.5+2.75) × Gonzalez(원거리 탄성 결합) = 경쟁이 아니라 보완.**
    ⚠ 이견 하나: **이 칸은 층 ① 안이 아니라 (1)(2)(2.75)(3) 전부와 교차한다** — 결합은 접촉면적 `a`(층 2)도
    바꾼다(위 §B).  "층" 으로 쓰되 **"다른 층과 교차 가능" 각주**를 달 것.
  - ★ **Giannis 대조군 판정 = 아니다 (2026-08-25 정정, 지우지 않고 남김)**: 이 카드 초안은
    *"Giannis 초록의 **strain-based** multi-contact model = 이 논문"* 이라고 판정했으나 **틀렸다.**
    같은 날 정본에 올라온 `papers/giannis2021_stress_based_multicontact_dem.md` 확인 결과 —
    그 baseline 은 **Brodu, Dijksman & Behringer, PRE 91 (2015) 032201** (Giannis 가 **"MC-strain"** 이라 명명)이고,
    **Gonzalez–Cuitiño 는 Giannis 의 참고문헌 [24]** 로 *"접촉 의존성 선행 4계열"*
    (Gonzalez–Cuitiño [24] · Frenning [25] · Celigueta [26] · GEM/Karanjgaokar [27]) 중 하나로만 언급된다.
    ★ **계보 축 분류는 맞았다** — Giannis 카드 §7-1 축 B 가 이 논문을 Brodu 와 같은 **non-binary** 쪽에 놓는다.
    ★ **남는 우위**: 같은 변위 축에서 **Brodu 는 γ 가 있고 O(C²)+반복**, **이 논문은 자유변수 0 · O(n̄N_c)**.
    ⇒ **우리가 변위-기반 결합을 시도한다면 Brodu 가 아니라 이 논문 쪽이 싸고 감사 가능하다.**
    ★ **세 정식화가 같은 실험(Tatara 1989 고무구)을 각자 복원한다** — Giannis 카드 Fig 4 기록으로
    δ/r=40 % 에서 실험 ≈433 vs 고전 DEM ≈245 kPa(**1.77× 과소**), MC-strain(γ=0.55)·MC-stress(β=1.71) 둘 다 복원.
    ⇒ **그 한 곡선은 셋을 구분하지 못한다.** 구분력은 **다입자·다배치 예측**에 있고,
    **이 논문은 그 시험을 하지 않았다**(무질서 침대에 실험 대조 없음).
    ⛔ **확보 1순위 2건**: **Brodu 2015**(같은 축의 유일 경쟁자 + 광탄성 하이드로겔 다입자 실측) ·
    **Harthong 2009**(IJSS 46, 3357 — FEM 주기격자 fitting, **비국소+탄소성+고밀도** = 이 논문의 *소성판*).
  - **LIGGGHTS 이식**: 논문 주장은 오버헤드 **O(n̄ N_c)** + *"기존 코드에 필요한 유일한 수정"*. 우리 평가는
    **주장보다 어렵다** — (i) 한 스텝 안의 수렴 반복이 이웃리스트 다중통과 + `g_NL` MPI comm 을 요구,
    (ii) per-particle 접촉리스트+각도를 **고스트까지** 필요(halo 확장), (iii) 겹침 0 접촉 때문에 후보 컷오프 확대.
    ⇒ **권고 = P0(후처리 진단만, 코드 변경 0) 먼저**, P1(명시적 1-반복, 힘커널 ~2n̄ 배)은 P0 결과 유의할 때만,
    P2(완전 구현)는 **보류**(hooke/hysteresis 의 접촉 **이력변수**가 반복 안의 접촉 생성/소멸과 충돌).
    ⚠ 논문에 **벽시계·반복횟수 수치 없음** → "3–10× 느려짐" 은 **우리 추정**.

> 2026-11-12 추가 — `harthong2009_high_density_compaction_dem_voronoi_contact_law` [Harthong09] (Harthong · Jérier · Dorémus · Imbault · Donzé, Int. J. Solids Struct. 46 (2009) 3357–3364 · DOI 10.1016/j.ijsolstr.2009.05.008 · 입자마다 FE (MDEM · ABAQUS · 3D) → DEM (YADE) · 납 · 마찰 없음 · 단분산 · 실험 없음) — 위 두 줄이 '확보 1 순위 · 미보유' 로 지목한 논문 · 이제 카드 있음.
> · ★ **결합 꼴이 다르다**: 접촉 강성 S = S₁(h) + S₂(ρ) · ρ = 그 구의 Voronoï (radical) 셀로 잰 국소 상대밀도 (쌍 평균) · S₂ ∝ (ρ − ρ₀)²/(1 − ρ) 가 ρ → 1 에서 발산 = **입자 부피 구속**으로 한 구의 모든 접촉을 묶는다 (이 축의 변위 기반 비국소 · 응력 기반 다접촉과 다른 셋째 꼴) · 맞춘 값 = 계수 함수 5 (n₂ 의 함수 · 인쇄 숫자 10) · 맞춘 대상 = 단순 입방 격자 FE 곡선 (실험 아님).
> · ⚠ **'탄소성' 은 일부만**: DEM 법칙은 **탄성 없는 강소성** σ = K₂εⁿ² (K₂ 20.5 MPa · n₂ 0.24) — 탄성 · 제하 가지 없음 (탄성은 FE 입자에만 · 그 효과도 버림) · ⚠ **'격자별 case-by-case 특성화 필요' 는 이 논문 문장이 아니다** — 원문은 SC 에서 맞춘 법칙을 *"extrapolated to random packings, under every loading"* 한다고 쓴다 (p.3358 · 실제 검증은 BCC · 무작위 정수압뿐).
> · 숫자: 독립 접촉 한계 ≈ 0.8 (문헌 요약) · SC FE 독립 범위 h/R 0.15 (정수압) / 0.35 (die) → ρ 0.662 / 0.635 [카드 산술] · 무작위 15 입자 Storåkers ↔ FE 일치 ρ < 0.85 (저자 설명 = 단일 접촉 과대 ↔ 비압축 · impingement 누락의 상쇄) · 새 법칙 ≈ 0.95 · 강체 판정의 2 차 접촉 0.87 · 0.91 ↔ FE 0.80 · 0.83 · ⛔ 절대값 전이 금지 (납 · mm 구 · 힘 F/(K₂R²) 만).

---

- **★★★ Paulick 2015 (`papers/paulick2015_elastic_particle_properties_dem_review.md`, Powder Technol. 283, 66–76)
  — "E 를 낮추면 벌크가 *선형으로* 따라온다" 의 문헌 근거, 그리고 그 청구서 (2026-08-25 신설).**
  Coetzee 2017 이 *보정 방법론* 을 맡았다면 이쪽은 **탄성 파라미터 자체의 물리·민감도**를 맡는다.
  이 축(A)에 주는 것은 다섯 가지다.
  - **① ✅ "E 가 도달밀도를 정한다" 가 문헌에서 *선형관계* 로 확립돼 있다 — 독립 4건.**

    | 관계 | 계 · 스윕 | 코드 | 출처 |
    |---|---|---|---|
    | k_n ∝ **구속 벌크계수** | 오이도미터 2D (0–80 kPa), k_n 10→500 kN/m (**50×**) | PFC2D | Coetzee & Els [21] |
    | G ∝ **벌크강성** | 단축압축 18k 입자 주기경계, G 10⁴→10¹¹ Pa (**10⁷×**) | EDEM H–M | Lommen [23] |
    | E ∝ **성립 벌크계수** | 동적 콘 관입, E 2.9/9/29 GPa | 자체 3D | Yohannes [24] |
    | 강성 = 하중–변위의 **주** 파라미터 | 오이도미터 3D **비구형** | PFC3D | Coetzee [30] |

    ⇒ 우리 MPM E-sweep(**E 24 → porosity 33–38 % · E 1.35 → 8 %**)과 **부호·구조가 일치**한다.
    이 절 제목("E_SE 강성이 floor를 정한다")이 **문헌으로 뒷받침된다.**
  - **② ★★ (b)형 보정(벌크를 *맞추려고* 낮추기)에 대한 유일한 명시적 허가 문장** (§2.2 p.71):
    *"All authors found a **linear relationship** between the applied elastic parameter … and the bulk modulus
    which **enables the DEM user to scale down the stiffness parameter** for this specific application and for
    determining the bulk modulus."*  선형·단조 사상은 역함수를 가지므로 **"원하는 벌크계수를 주는 강성 고르기"**
    가 리뷰 자체 논리로 정당하다.  ⚠ 단 **사례 논문은 0편** (배수 보고도 0) — **원리적 허가이지 선례가 아니다.**
  - **③ ⚠ 같은 문단이 붙이는 청구서 — 하필 우리 전달망 앞으로 온다.**
    *"However, a scale down in stiffness leads to a **different compression behaviour** and, thus,
    **different force chains and distributions of normal force values may develop**."*
    정량 예시가 리뷰 안에 있다 — **Xu [38]** E 70 MPa vs 70 GPa (**÷1000**): 배출률·유동프로파일은 불변인데
    평균 압축력 1.97 vs 2.99 (×10⁻⁴ N, **1.5×**), **최대 압축력 40.6 vs 364.4 (×10⁻⁴ N) = 8.98×**.
    ⇒ **평균은 전이되고 꼬리는 전이되지 않는다.**  우리 σ 는 접촉당 A(δ) → Holm R = 1/(2σr_c) 의 망이라
    **힘/면적 *분포* 에 민감** ⇒ 이 리뷰의 자로 잰 정확한 판정은
    **"porosity 는 맞춰도 되고, 힘 분포는 아직 못 믿는다"** 다.
    (부분 대응 = Stage-E 5-regime capped area · MPM 독립 이산화; **미대응 = 힘 분포 자체를 실험과 대조한 적 없음**.)
  - **④ ⚠ 우리에게 불리한 조항 — 구(sphere)를 쓰면 마찰이 더 중요해진다.**  §2.2 p.71:
    *"the stiffness value has the most significant impact **as long as real particle geometries are applied
    and no ideal spherical particle shapes are used**.  For the case of **spherical shapes, the friction
    coefficient becomes more important**."*  ⇒ 우리는 구를 쓰고 **마찰 민감도를 한 번도 재지 않았다**
    → **F-C1 의 우선순위가 이 문헌으로 한 단계 올라간다.**
  - **⑤ 배수 자체는 이 문헌군에서 작다 (사실, 인용 가능).**  Nakamura [66] Hertz값 3.8×10⁶ N/m 대비
    **÷475–4,750** 을 저자가 *"reasonable enough"* 로 판정 · Xu [38] **÷1,000** · Cleary [5] 스윕 ÷10⁴ ·
    Lommen [23] 스윕 ÷10⁷  **vs 우리 ÷17.8**.
    ⇒ *"18 배가 허무맹랑하게 크다"* 는 비판은 **이 문헌군의 자로는 성립하지 않는다.**
    성립하는 비판은 **배수가 아니라 응력 영역**이다 (리뷰 최대 **≈96 kPa** vs 우리 **300 MPa = 3,125×**).
  - ⛔ **넘지 말 것**: *"Paulick 이 우리 18× 를 승인한다"* (사례 0편 · 응력 3,000× 밖) ·
    리뷰 안의 **E 값을 우리 재료 앵커로 쓰는 것** (소재 무관 리뷰; LPSCl·배터리 언급 **0회**) ·
    **인용 ②를 ③ 없이 단독 인용** (체리피킹 — 같은 문단이라 리뷰어가 바로 찾는다).

> 2026-11-12 추가 — `lommen2014_dem_speedup_contact_stiffness_reduction_bulk_behavior` [Lommen14] (Lommen · Schott · Lodewijks, Particuology 12 (2014) 107–112 · DOI 10.1016/j.partic.2013.03.006 · EDEM Hertz–Mindlin · 3D 구 · 입자 G 10⁴–10¹¹ Pa 스윕 · 연화 목적 = 계산 시간 · 실험 없음) — 위 Paulick 블록 ① 표의 'Lommen [23]' 행 · Coetzee 블록 ⑤ 의 'Lommen [81]' 의 원문 · 이제 카드 있음.
> · ★ **'linear correlation' 은 log–log 직선이다**: 원문 그림 7 (p.110) = log–log 축 · 점 7 개와 그려진 직선 모두 기울기 **0.591** [판독] — 벌크 강성 7.51 × 10³ (G 10⁵) → 2.76 × 10⁷ N/m (G 10¹¹) = 6 자릿수 G 에 **3,669 배** (비례면 10⁶ 배).  ⇒ 위 ① 표의 '∝' · ⑤ 의 '선형' 을 비례로 읽으면 원문과 다르다 (단조성만으로 서는 ② 의 역함수 논리는 그대로 [카드 해석]).  그 '단축압축' = 옆 주기 경계 · 18,000 구 침대에 **50 kg 블록을 0.2 m 에서 떨어뜨린 동적 시험** (고유진동수 → 벌크 강성 · 정하중 ≈5.45 kPa [카드 산술]) · 이 시험만 G 10⁴ 이 *"impossible"* (p.110) 이라 폭은 10⁵–10¹¹ (단일 충돌 · 안식각은 10⁴ 포함).
> · ★ **문턱 = 평균 법선 겹침 ÷ 반지름 0.3–0.34 %** (안식각 G ≥ 10⁷ · 관입 G ≥ 10⁸ 에서 큰 차 없음 · 판정 규칙 *"compare the normal overlaps and not the stiffness or shear modulus"* p.108 = Coetzee 블록 ④ 가드레일 계열) · **벌크 강성 · 벌크 반발에는 안전 범위가 없다** (무를수록 반발 ↑ · 입자 C_R 0.5 → 0.01 로도 G 10⁶ 침대 ≈0.7 · p.110–111) · 관입은 단단한 입자에서 한 입자가 힘의 30 % (꼬리) — ③ 의 '평균은 전이, 꼬리는 아님' 과 같은 방향.
> · ⚠ 이 문턱은 **속도용 연화 (b) · 저응력 (중력 · 충돌 · kPa)** 의 판정선 — 같은 E 에서 응력 5.5 × 10⁴ 배 (5.45 kPa → 300 MPa) 면 Hertz 겹침 ≈1.4 × 10³ 배 [우리 산술] ⇒ 우리 순수 SE ⟨δ⟩ (반지름의 22–24 %) 가 문턱을 넘는 것은 '연화가 결과를 바꾼다' 의 증거가 아니라 '이 문턱이 해당 없음' 의 증거 · ⛔ 넘지 말 것: *"Lommen 이 우리 18× 연화를 안전하다고 보증한다"* (속도형 (b) ↔ 우리 보정형 (a)) · *"벌크 강성 ∝ 입자 강성"* · 숫자 전이 (유리 · 철광석 펠릿 값 · mm 구 · Hertz–Mindlin ↔ 우리 hooke/hysteresis).  쓸 수 있는 말 = *"DEM 에서 입자 강성은 벌크 강성 · 반발 · 장비 힘을 바꾼다 (Lommen 2014)"* — E_eff 가 물성이 아니라 보정 손잡이라는 frame [2] 의 방향 근거.

> 2026-11-12 추가 — `morenoatanasio2007_contact_stiffness_surface_energy_fluidization_cohesive_dem` [MA07] (Moreno-Atanasio · Xu · Ghadiri, Chem. Eng. Sci. 62 (2007) 184–194 · DOI 10.1016/j.ces.2006.08.036 · CFD-DEM (CCDM) · 98 µm 모의 입자 45,000 · 의사 3D 단층 · 선형 스프링 κ 50 · 50,000 N/m × γ 0.37 · 3.7 mJ/m² · 실험 없음) — 위 Paulick 블록 표의 '[63]' (유동화 행) 의 원문 · 이제 카드 있음.
> · ★ **강성 × 점착 연동**: γ 0.37 은 κ 와 무관하게 유동화의 질이 같음 (그래도 정상 배위수 0.67 ↔ 0.004 · 평균 힘 ≈117 배 [판독]) · γ 3.7 은 κ 50 = 덩어리 · 채널 · *"fluidization is never achieved"* (p.191) ↔ κ 50,000 = 덩어리 붕괴 → 유동화 (0.3 m/s 배위수 3.59 → 0.35 [판독]) — **떼는 힘 F_OFF = 3πγR\* (0.854 µN [카드 산술]) 이 같은데** 갈렸다 · 침강 충전율도 κ × γ 에 같이 걸림 (κ 50: 0.537 → 0.507 · κ 50,000: 0.538 → 0.55 [인쇄 표 3]).
> · ★ Lommen 블록의 겹침 문턱 (반지름의 0.3 %) 과 나란히: 이 논문 네 계의 끝 평균 변형 ÷ R = 0.082 · 0.055 % (κ 50) · ≈10⁻⁵ % (κ 50,000) [판독 · 카드 산술] — 모두 문턱 아래인데 점착 거동이 갈렸다 ⇒ **점착이 있으면 비점착 연화의 겹침 기준만으로 '연화 무해' 를 말할 수 없다** [카드 해석] · 정적 평균 힘은 하중 균형이 정하고 (표 3 네 층 *"within the same order of magnitudes"* p.187) 변형은 κ 를 따른다 (끝 변형 비 ≈1,170 · 1,300 [판독 · 카드 산술]).
> · ⚠ 압밀 (300 MPa) 이 아니다 — 중력 (층 바닥 ≈0.23 kPa [카드 산술]) + 기체 항력 · 98 µm · 선형 스프링 (κ 는 물성 아님) · 네 점 한 번씩 · 표 3 힘 행과 그림 3 · 4 의 계 순서가 반대 (카드 §3-8 ③) · ⛔ 넘지 말 것: *"우리 18× 연화가 압밀 결과를 바꾼다는 증거"* · γ · κ 값 전이.  쓸 수 있는 말 = *"점착이 있으면 강성 선택이 결과를 바꾼다 (같은 떼는 힘에서도) — 연화의 무해성은 점착 도달 거리와 평형 겹침의 비로 따로 확인해야 한다"*.

> 2026-11-16 추가 — `silbert2001_chute_flow_bagnold_spring_dashpot_hertz_dem` [Silbert01] (Silbert · Ertaş · Grest · Halsey · Levine · Plimpton, Phys. Rev. E 64, 051302 (2001) · DOI 10.1103/PhysRevE.64.051302 · 자체 MD/DEM · 2D 원판 + 3D 구 · 단분산 · 무점착 · 중력 경사면 흐름 · Model L 스프링–감쇠 / Model H Hertz + 저장 접선 변위 u_t 의 Coulomb 절단 · k_n 2 × 10⁵ mg/d · 실험 없음) — `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` [34] · `haervig2017_jkr_adhesion_rolling_reduced_stiffness_dem` [30] · `shi2019_high_am_loading_particle_size_assb` [22] 가 인용한 'gran/hertz/history 꼴' 의 원문 · 이제 카드 있음.
> · ★ **강성 낮추기의 원문 근거와 그 영역**: 유리 k_n^glass = O(10¹⁰) 대신 O(10⁵) (≈5 × 10⁴ 배 무름 [카드 산술]) 를 **계산 시간 때문에** 골랐고 (p.4), k_n 2 × 10⁴–2 × 10⁶ 에서 *"the effect of variations in k_n is minimal, provided k_n is sufficiently large"* (p.8 · Fig. 11 — 10 배 무른 쪽 몸통 φ −≈0.01 · 표면 속도 +≈20 % [판독]) · 몸통 밀도는 μ 0.15–1.0 · ε · k_t/k_n · γ_t 에도 둔감하고 속도는 민감하다 (§III B).  ⚠ 그 영역 = 중력 흐름 (3D 바닥 σ ≈40 mg/d² · 겹침 ≈3 × 10⁻⁴ d (L) · ≈4 × 10⁻³ d (H) [카드 산술 · 자릿수]) — 우리 순수 SE ⟨δ⟩/d ≈ 0.11 (위 L371) 의 1/25–1/400 · 위 Lommen 블록과 같은 '속도형 (b) · 저응력' 판정선.  ⛔ 넘지 말 것: *"Silbert 2001 이 강성을 낮춰도 밀도가 안 바뀐다고 했다 → 우리 18 배 연화 무해"* (하중 영역 · 연화 이유가 다르다).
> · ★ **우리 압축 덱의 법선 법칙은 이 논문 꼴이 아니다**: 원문 *"We ignore hysteretic effects between loading or unloading normal contacts"* (p.4) · 스스로 *"a reduced version of that employed by Walton and Braun [22], developed earlier by Cundall and Strack [28]"* — 우리 `hooke/hysteresis` (이력 · 잔류 겹침 δ₀ · 점착 k_c) 의 원전은 `luding2008_cohesive_frictional_contact_models` (← Walton–Braun 1986) · 이 논문은 `tangential history` · Coulomb 절단 · m_eff 감쇠 · Hertz 배율 f(δ/d) = √(δ/d) 의 원문으로만 인용한다 (다분산 √(R_iR_j/(R_i+R_j)) 배율 · LAMMPS 이름 · E · ν 매개변수화는 원문에 없다).
> · ★ **단위 시험 기대값 (U5 · D0 감사)**: 식 (10)·(11) ε = exp(−γ_n t_col/2) · t_col = π(2k_n/m − γ_n²/4)^(−1/2) 가 표 I 의 ε 0.92 · 0.88 을 재현 (0.920 · 0.883 [카드 산술]) · *"δt ~ t_col/50"* (t_col/δt 49.7) — 우리 덱도 가장 단단한 가지 (이력이면 k̂₂) 로 t_col/δt 를 점검.
> · 쓸 수 있는 말 = *"DEM 접촉 매개변수 (강성 · 마찰 · 반발) 를 바꿔도 중력 흐름의 몸통 밀도는 둔감하고 속도는 민감하다 (Silbert 2001)"* — 압밀 영역에서의 둔감성 증거로 쓰지 않는다.

> 2026-11-16 추가 — `walton1993_chute_flow_hysteretic_normal_3d_tangential_contact_dem` [Walton93] (O. R. Walton, Mech. Mater. 16 (1993) 239–247 · DOI 인쇄 없음 · 자체 3D DEM · 단분산 1 mm 구 · 17° 경사면 중력 흐름 · WB 이력 선형 법선 K₁α / K₂(α − α₀) · e = √(K₁/K₂) · 2D 면 증분 접선 식 (1) · 실험 없음) — `pfeffer2001_dry_particle_coating_engineered_particulates` [116] · `silbert2001_chute_flow_bagnold_spring_dashpot_hertz_dem` [23] · `paulick2015_elastic_particle_properties_dem_review` [25] 가 인용한 '이력 접촉 (WB) 의 3D 판' 원문 · 이제 카드 있음.
> · ★ **강성 연화는 중립이 아니다 (원문)**: *"An unanticipated finding is the pronounced sensitivity of the velocity and character of the deeper flows to the effective stiffness"* — 무른 구 정적 겹침 ≈0.5 % · 동적 ≤5 % of d · 강성 ×10–×100 → 깊은 흐름 (N/σ² > 10) 느려지고 전단층 두꺼워짐 · 얕은 흐름만 둔감 (p.246) · Fig. 2 [판독]: N/σ² 20 에서 K 100 ↔ 1000 평균 속도 비 1.33 [카드 산술] → 우리 순수 SE (하중지지 침대) 평균 겹침 ⟨δ⟩ ≈ 지름의 11–12 % (`coetzee2017_dem_calibration_review` L811) 는 그 '큰 겹침' 의 두 배 이상 — 이 논문을 '연화해도 된다' 의 근거로 쓰지 않는다 (흐름 ≠ 압밀 · 크기 전이 없음 · 우리 정당화는 frame [2] 의 실험 맞춤).
> · ⚠ **2 차 인용 함정**: `paulick2015_elastic_particle_properties_dem_review` [25] 줄의 *"not affected by a reduced elasticity as long as the overlap stays within a range of 1–10 %"* · '1–10 % 상한' 은 이 원문 (9 쪽) 에 없다 (원문 = 정적 0.5 % · 동적 ≤5 % · 깊은 흐름 민감) — 겹침 상한 비교에 그 줄을 쓰지 않는다 (Paulick 원문 대조 [미확인]).
> · ★ **탈압 회복 = 이력 비의 출력** [카드 산술]: 이 꼴에서 접촉 하나의 잔류 겹침 α₀ = (1 − e²)α_max · 우리 덱 k̂₂/k₁ = 5 (SE–SE · `luding2008` §7.1) 면 80 % 잔류 · 20 % 회복 → DEM 탈압 되돌아옴은 E · ν 가 아니라 덱 이력 비가 정한다 (단계 6 등록에 그 비를 같이).

- **★★ 2026-09-03 — [Cronk26] (`papers/cronk2026_lis_positive_electrode_geometry_fem.md`, *Nat. Commun.* 17:3298)
  = "porosity 를 **입력으로 고정**하면 무엇을 못 묻게 되는가" 의 교과서적 대조군**
  - 그들: 확률적 voxel 생성기(MATLAB, Duquesnoy 2020)에 **pore = 10 vol% 를 입력**으로 넣고, 그 위에서
    τ·표면적을 읽는다.  **모델에 압력 변수 자체가 없다** — 성형압·Heckel·다압력이 원리적으로 불가.
    게다가 FEM 단계에서는 그 10 % 마저 *"the electrode was assumed to be **fully compact (no porosity)**"*
    로 지운다 ⇒ **역학이 수송과 다른 기하 위에서 돌았다**(같은 Fig 5 안에서 두 전극을 비교).
  - 우리: LIGGGHTS 300 MPa 압밀 → ε_sphere 산출 · MPM wallP/hold · Heckel P_y 138 MPa · 다압력 스윕.
  - ⇒ **frame[3] 정면 대비**: 그들은 porosity 를 *가정*하고 우리는 *예측*한다.  그 대가로 그들은
    "이 조성·이 압력에서 porosity 가 얼마인가"를 **물을 수 없다** — 실제로 논문 전체에 **porosity
    실측값이 0건**이고, 사이클 후 변화는 *"an increase in porosity"* 라는 **정성 서술뿐**이다.
  - ⚠ 그러므로 **이 논문은 §A 의 porosity 표에 숫자를 한 줄도 기여하지 못한다.**  기여하는 것은
    §A 의 *경계조건* 쪽이다 ↓
  - **★ 작동 스택압 원장에 75 MPa 행 추가** (Doux 5 · Lee 2 · Luan 30 · Minnmann 40 · Wang 110 옆):
    펠릿 셀 **손조임 75 MPa · 25 °C**, operando 압력 변동(digitized, **TREND only**)
    **|ΔP| ≈ 1.6 MPa (LiSi‖S) · ≈0.4 (µSi‖Li₂S) · +4.7 (LiSi‖LCO) · +1.8 (Si‖LCO)** ⇒ **ΔP/P < 1.5 %**.
  - **★ 제조압 ≠ 작동압이 한 논문 안에 다 있다**: 분리막 **375 MPa 3 min**(→450–500 µm) · 양극 3 ton 5 min ·
    LiIn/Li₂Si **125 MPa 30 s** · 파우치 **WIP 500 MPa @ 80 °C** → 작동은 **75 MPa(펠릿) / 10 MPa(파우치, 60 °C)**.
    ⚠ 헤드라인 *"low stack pressure 10 MPa"* 는 **60 °C 조건**이다 — 25 °C 저압 데이터는 없다.
  - **★★ RVE 대표성 — 우리가 정량으로 앞서는 자리**: `derived(ours)` 세 "RVE"의 **변당 입자 지름 개수가
    2.0–2.5 / 6.7 / 18.7**, 박스 안 S 입자 수가 **≈8 / ≈200 / ≈3,300** 으로 **400배** 다르다.
    Bulk(200 µm 박스, R 25–50 µm)는 사실상 **입자 8개짜리 셀**이고, 조건당 3 침대인데 **산포가 0건**이다.
    TauFactor 자신이 **RVA(representative volume analysis)** 를 제공하는데(우리 카드
    `taufactor_tortuosity_factor_tomography_tool` §4(C)) 실행 흔적이 없다.
    ⇒ 우리 `d_h/dx ≳ 3.5` 게이트 + 시드 앙상블 + prereg 판정선이 **문헌 대비 실질 우위**라는 근거.


- **★ [Lee25-EES] Kwon-Hyung Lee 2025 (EES 18, 8446) — 건식 후막 전극 porosity 실측 27.1 % + "설계 목표가
  반대" 라는 정정** (digest `papers/lee2025_dual_fibrous_ptfe_dry_electrode.md` §4 · §10.4;
  ⚠ **액체계 LIB**, 황화물 SE 0회)
  - **stated**: Hg 압입 porosity **SDE 27.4 % / DDE 27.1 %** (Fig 2a 범례), 최빈 기공경 **≈35–40 nm** 양쪽 동일,
    전극 두께 **180 µm**, 면적질량 **56.1 mg cm⁻²**, 밀도 **3.1 g cm⁻³**, 조성 NCM811:PTFE:CB = **90:3:7**.
    ★ SDE 만 **70–80 nm 어깨 + >100 nm 꼬리**가 두껍다 = "국소 응집으로 생긴 무작위 대형 공극".
  - 🧮 **DERIVED (우리 계산, 가정밀도는 논문에 없음)**: 56.1 mg cm⁻² / 180 µm = **3.117 g cm⁻³** ✓(Table S3 3.1).
    ρ_true = 100/(90/4.75 + 3/2.2 + 7/2.0) = **4.20 g cm⁻³** → **ε = 25.8 %**.  Hg 실측 27.1 % 와 **1.3 %p 이내**
    ⇒ 두 값이 서로 뒷받침 (밀도 가정 감도 ±1.3 %p).  상별: **NCM 58.0 · CB 10.7 · PTFE 4.2 · pore 27.1 vol%**
    ⇒ ★ **"3 wt% PTFE ≈ 4.2 vol%"** = 우리 복셀 예산 감각 (우리 SBE 1.0 / DBE 0.5 wt% 는 그 1/3·1/6 규모).
  - ⚠⚠ **우리 15.6 %(DEM real_14) · 16.7 %(MPM) · 10 %(Minnmann pure-SE) 와 나란히 놓지 말 것 — 불일치가 아니다.**
    ① **설계 목표가 반대다**: 액체계는 공극이 **이온을 나르므로 열어 두는 것이 목적**이고, 우리 ASSB 는 공극이
    **죽은 부피**라 닫는 것이 목적이다.  ② **규약이 다르다**: Hg 압입(침투 가능 기공만, 표면 거칠기 과대계상) ≠
    우리 **ε_sphere**(구 부피 합) ≠ ε_union.  CLAUDE.md 의 "모든 porosity 는 ε_sphere 로 통일" 규율은
    **우리 내부 규약**이고 문헌 Hg 값에 적용되지 않는다.
  - ★ **쓸 수 있는 것 = 같은 논문 안의 SDE↔DDE 차이**: 27.4 vs 27.1 %(**같다**)인데 σ_e 는 1.4배, 인장은 3배
    다르다 ⇒ **"porosity 가 같아도 미세구조 균일도가 전달·역학을 가른다"** = 우리 §B/§C 논지의 실험 예시.
    (논문 자신도 율속이 SDE≈DDE 인 이유로 "same composition and porosity" 를 든다.)
  - ⛔ **압밀 축으로는 못 쓴다**: **롤프레스 압력 미기재 · 다압력 스윕 0 · NCM 입도 미기재** ⇒
    Heckel·σ-vs-P·packing/Furnas 어느 것도 불가.

> ⭐⭐⭐ **2026-09-15 추가 — [He26Cal] areal density 스윕은 *조건부 독립 앵커* 다.**
> (`papers/he2026_dem_calendering_inhomogeneity_areal_density.md` — He·Zhang·Hao·Sun·Xu·Chen,
> *J. Power Sources* 696 (2026) 241479 · EDEM 2024 상용 + EEPA 탄소성 접촉 + JKR 집전체)
>
> **왜 값진가**: **같은 조성·같은 압밀도에서 두께(면적로딩)만** 15.2 → 20.0 mg cm⁻² 로 5점 스윕한,
> 우리 litdb 안에서 사실상 유일한 문헌 자료다. 우리 축에서 두께는 `σ_e` Stage 22.5 의
> `(T/d_AM)^β_T` + `g_thin` 게이트로만 **간접적으로** 들어간다 — 독립 스윕이 없다.
>
> ⛔ **그런데 소재계가 다르다.** NCM622 **97.77 wt%** + CBD 2.23, **SE 가 없고** 공극은 액체전해질이
> 채운다. 공극의 **역할이 정반대**다 — 그들은 이온 통로라 열어 두고, 우리(ASSB)는 죽은 부피라 닫는다.
> ⇒ **전이 가능한 것은 "방향과 구조" 뿐**이고 porosity 목표치·절대값은 나란히 놓지 않는다.
>
> - ✅ **쓸 수 있는 것**: ① 면적로딩이 오르면 힘분포 불균일도·접촉수·입자 파손이 **어느 방향으로** 가나
>   ② `hold`(변위 제어) 정지 규약이 우리 MPM `hold` 와 **같은 종류**라 프로토콜 수준 비교가 선다
>   ③ 재하율 Mach ≈ 1e-6 로 **준정적성이 우리보다 낫다** (우리 MPM 관성 혼입 우려의 외부 기준점)
> - ⛔ **쓸 수 없는 것**: **하중분담(force share)** — 상이 하나뿐이라 `f_AM ≡ 1` 이고 "분담" 이
>   정의되지 않는다. **Heckel P_y** — 그들 1,010–2,921 MPa(우리가 3점으로 파생) vs 우리 138 MPa 는
>   다른 상·다른 압력창이다. **수송 삼중항** — 이 논문에 σ_ion/σ_e/κ 가 0건이다.
> - ⚠ **캘린더링 ≠ 단축 프레스**: 그들은 롤 압연(R=400 mm)을 **평판으로 근사**하고 롤 속도는 환산식으로만
>   넣는다. 우리 MPM 단축 플래튼과 **섞어 인용 금지**.
> - ⚠ **그림 0장 판독** — 원본 PDF 가 `litdb/inbox/` 에 없어 크로핑을 못 만들었다. 위 서술은 전부
>   digest 본문 기준이고 **그림에서만 읽은 값은 하나도 없다**.
>

> ⭐⭐ **2026-09-26 추가 — [Zhang26XCT] 하중 중 vs 제하 후 공극률을 *같은 DEM 안에서* 보여 주는 캘린더링 자료.**
> (`papers/zhang2026_xct_dem_cathode_calendering_peel_calibration.md` — Zhang·Gao·Xiao·Ding, *JOM* (2026),
> DOI 10.1007/s11837-026-08748-x · Hertz–Mindlin + linear parallel bond(코드 미명시) · X-CT(Ebner 2013) 초기구조 · 박리 보정)
>
> **왜 값진가**: 같은 RVE 를 30/60/200 MPa 로 누르고 **제하까지** 푼다. 하중 중 공극률 **0.333**(stated) / ≈0.280 / ≈0.152 →
> 제하 후 **0.411**(stated, 실험 0.412) / ≈0.370 / ≈0.319 (figure-read, 카드 Fig 4b·4c). 우리 DEM 서보·MPM `hold` 공극률은
> **하중 중** 값이고 실험 공극률은 대개 **다이 밖(제하 후)** 값이다 — 그 둘이 한 모델 안에서 **0.08–0.17** 벌어진다.
>
> ⛔ **소재계가 다르다.** NMC111 + CBD(PVDF/CB) 액체계 LIB, **SE 가 없다**. ⇒ 전이 가능한 것은 **구분 규율과 제하 곡선의 모양**뿐이다.
>
> - ✅ **쓸 수 있는 것**: ① 인용할 때마다 **at-load / out-of-die** 를 병기하는 규율 ② 제하 회복의 **≈ 절반이 5 MPa 아래**에서
>   일어난다는 모양(figure-read) → ASSB **적층압 하 공극률** 가설의 방향 ③ ER = (h_제하 − h_하중)/h₀ **11–16 %**(derived) 가
>   Sangrós 2019 의 10.25 → ~17 % 와 같은 밴드 = 강체구 + bond DEM 부류의 공통 거동 ④ RVE σ_zz ≈ 플래튼 응력
>   (30.4 @30 · 198.5 @200 MPa, stated) 자기 일관 검사 + 측압계수 K **0.40 → 0.68** (derived)
> - ⛔ **쓸 수 없는 것**: 공극률 절대값 · springback 크기(취성 bond + 탄성 Hertz 의 산물 — 우리 SE 소성과 기전이 다르다) ·
>   **W_V 2002 Wh L⁻¹**(하중 상태 값 — 200 MPa 제하 후 구조로는 ≈1,680, derived) · E 대조(그들 연화 대상 = **CBD bond Ē* 0.3 GPa**,
>   우리 = **SE 1.35 GPa** — 다른 상·다른 역할, 같은 frame[2] 인식론일 뿐)
> - ⚠ 하중 중 **0.152 @200 MPa 는 우리 "강체구 floor ~20 %" 아래**다 — 넓은 실측 PSD(반지름 ≈0.5–16 µm) + CBD 소구 + 탄성 겹침 +
>   미기재 공극률 관례. ⇒ **"~20 % floor" 는 PSD·관례·하중상태에 조건부**라는 반례로 기록한다 (제하 후 0.319 는 floor 위).
> - ⚠ 검증은 **제하 후 공극률 4점**뿐이고 보정 표적과 분리되지 않았다(카드 §10 L4). 실험 계열이 자체 측정인지 Ebner 값인지 불명(L3).
>

> 🧪⭐ **2026-09-22 추가 — [Jung26] *사이클 후* 공극률·피복률 실측 (`papers/jung2026_sio2_cosubstitution_mechanical_argyrodite.md`)**
> ⛔ **값 대조를 하지 않는다 — `our_dem_baseline.md` 는 값 0 개 자리표시다.** 여기 적는 이유는
> 이 논문이 **우리 DEM 축이 아직 안 가진 시간축(사이클 후)의 실측 앵커 3 개**를 주기 때문이다.
> 나중에 DEM 기준값이 정본 승격될 때 **바로 걸 자리**로만 기록한다.
>
> - **전극 내부 공극률 ≈16.2 % → ≈8.7 %** (LPSCl → Si/O 공치환 LPSiSOCl), **50 사이클 후**,
>   **3D nano-XCT/XRM**(SKYSCAN 2214, **voxel 0.3 µm**, 70 kV/110 µA, 360°/0.2° 3-frame avg, ~16 h/시료,
>   NRecon 재구성 → **Avizo** 분할). `Fig. 6a,b` — **컬러바에 수치 눈금이 없다**(Low/Medium/High),
>   값은 Avizo 정량에서만 나온다.
> - **CAM 피복률(perimeter 기준) 76.8 / 75.7 % (사이클 전) → 57.6 / 72.8 % (500 사이클 후)**.
>   단면 SEM 을 **대비·밝기 조정 → green=CAM / red=void 색분할 → 둘레비**로 정량 (`Fig. 5c–f`, `Fig. S14`).
>   ⚠ **입자별 히스토그램의 분포가 크게 겹친다**(`Fig. 5e,f`, figure-read: LPSCl 봉우리 ≈45–55 %,
>   LPSiSOCl ≈55–90 %) — **N·오차막대 없음**. "평균" 임을 반드시 밝혀서 인용할 것.
> - **저스택압에서 차이가 더 벌어진다**: **7 MPa**, 100 cy @0.5 C 유지율 **88.84 % vs 97.49 %** (`Fig. 4c` 라벨).
>   65 MPa(6.5 N·m) 조립 조건의 500 cy 는 83.9 % vs 90.8 %. ⇒ **스택압 sweep 의 방향성 근거**.
>
> ⚠ **시점이 다르다** — XRM 공극률은 **50 cy**, SEM 피복률은 **500 cy**. 한 서사로 이을 때 명시한다.
> ⚠ **분리층 SE 도 같이 바뀌었다** (90 mg 을 312 MPa 로 먼저 압착) ⇒ *"복합 양극 안의 SE 만 바꿨을 때"* 가
> 격리되지 않았다. 실제로 `Fig. 3g` DRT 에서 **음극 영역 피크도 같이 갈린다**(figure-read ≈50 vs 32 Ω @ τ≈20 s).
> ⚠ **반복수·오차막대가 논문 전체에 없다** — 셀/시료 1 개로 읽힌다.
> 📐 **가압 이력(우리 압밀 모델과 맞출 것)**: SE 펠릿 **312 MPa** → 양극 적층 후 **437 MPa** 냉간압 →
> 조립 **6.5 N·m ≈ 65 MPa**. 양극 80:19:1 (NCM:SE:Super-P), 로딩 **11.4 mg cm⁻²**, SE D₅₀ **1.60/1.62 µm**.
> 🔗 기계 물성(B₀·E·경도)과 우리 DFT 대조는 **`comparison_vs_ours.md` §C** 가 정본이다 — 여기 중복하지 않는다.

> 2026-10-13 추가 — 하중 · 치밀화 6 편 (`miss2026_pressure_tortuosity_composite_cathode_coating` · `lee2025_heckel_argyrodite_powder_densification_nanoindentation` · `faka2026_particle_size_consolidation_strain_lpscl` · `thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography` · `heck2026_densification_sulfide_se_binder_scalable` · `diener2022_roll_gap_springback_calendering`):
> · 실험 밀도 · 두께는 **가압 중 (in-die) / 놓은 뒤 (out-of-die)** 를 병기한다 (정의 = Faka 2026 p.10 · Heck 2026 p.13).  회복값은 진밀도로 먼저 점검한다 — Diener 고하중 SB 는 간극 안 밀도 > 진밀도 (상한 ≈ 20–24 %) · Lee 2025 인쇄 TD 1.64 는 결정학 밀도보다 12 % 낮다 (CL-94 후보 보류) · Thompson 흡수 밀도 > 결정 밀도 (≥ 800 MPa).
> · 순수 황화물 SE 가압 중 300 MPa 공극 ≈ 13–26 % [판독 · 재료 · TD 표지 필수] (Faka 입경 40 → 4 µm 12.9 → 26.3 % · Lee 2025 LPSCl ≈ 15 %) · Heckel P_y 294–344 MPa (Lee 2025 LPSCl) ↔ 우리 DEM 138 MPa = 2.1–2.5 배 · Thompson NPD 격자 BM3 K₀ 22.9 GPa [우리 산술] ↔ MPM K 25.5 · DFT B₀ 26.23 (ν_SE 0.49 선택의 실험 근거) · Heck springback 6.7–10.4 % (LPS + HNBR) = 우리 언로딩 ρ_c 와 같은 꼴의 정의이지 앵커가 아니다 (RB-01 · 02 HOLD 그대로).
> 2026-10-13 추가 — `hippauf2019_dry_film_ptfe_sulfide_cathode_sheet` — PTFE 막을 300 MPa 로 누르면 ≈100 µm · 3.45 g/cm³ (계산 기공 ≈12 %, 입경 미확인).
> 2026-10-13 추가 — `frankenberg2025_milling_dry_processed_sulfide_cathode_microstructure` — 같은 조성에서 밀링만으로 기공 37.6 → 26.5 % — 혼합 · 분쇄 에너지가 압밀 뒤 기공을 바꾼다.
> 2026-10-13 추가 — `kawaguchi2023_doe_electrode_fabrication_dry_coated_ncm_lps` — 압축압 180 → 360 MPa 의 첫 용량 이득이 막자 혼합 +60.7 · 코팅 +10.8 mAh/g (Xs 0.1, 카드 산술) — 코팅이 압축압 의존을 줄인다.
> 2026-10-13 추가 — `kim2023_mechanofusion_ncm811_lpscl_core_shell_intimate_contact` — 300 MPa 양극의 계산 기공 36.6–42.4 % (측정법 미확인 — 우리 ps45 union 16.5–20.6 % 보다 큼).

> 2026-10-13 추가 — `pan2026_thesis_rate_capable_energy_dense_cathode_composites` — 액체 LIB 습식 NCM811: 두께 감소 0/20/40 % → μCT 거대 기공 38/35/30 % 이나 같은 두께에서 적재 ×1.51 이면 질량 수지 기공 ≈6.5 % [카드 산술] — CT 기공 ≠ 총 기공 (압축 앵커로 쓰지 않는다).
> 2026-10-27 추가 — `wolf2026_extruder_vs_batch_mixing_core_shell_dry_sulfide_cathode` — NCM85 3.8 µm 82 wt% + C65 2 · PTFE 0.5 건식 막: 683 MPa 공극 16.1 / 16.3 % · 800 MPa 12.6 ± 3.0 / 10.8 ± 2.4 % (압출 / 배치 — 혼합 공정이 압밀 뒤 공극을 오차 안에서 안 바꿈) · 캘린더 닙 ≈126 µm = 공극 ≈52 % [판독 · 카드 산술].
> 2026-11-06 추가 — `schmitt2026_chemomech_stability_dry_cathode_separator_sheets` — 건식 PTFE (0.5 wt%) 양극 시트 (선압 3 N/mm 캘린더 · sheet-sheet 은 조립 압축 없음) ↔ 437 MPa 펠릿: 기공 · 밀도 · 두께 **미측정** (저자: *"has not yet been performed"*) — 압밀 앵커로 쓰지 않는다 · 제조압 ↔ 적층압 81 MPa ↔ 측정압 200 MPa 가 다 다른 셀의 사례 (우리 300 MPa 상태는 어느 쪽 이력에도 안 맞는다 · 언로딩 트랙과 맞출 때 압력 셋을 따로 적는다).
> 2026-11-06 추가 — `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` — 같은 습식 NMC622 : LPSCl : CBD 69 : 27.6 : 3.4 양극을 CUP (≈116 MPa · 상온 · 30 s) ↔ WIP (400 MPa 등방 · 80 °C · 5 min) → 게이지 두께 −12 ↔ −26 % · 보고 기공 25.1 ↔ 10.9 % (식 (1) 성분 밀도 미공개 · 표가 함축하는 골격 2.41–2.47 g/cm³ 은 흔한 결정 밀도로 센 2.99–3.24 보다 25 % 낮다 — 그 밀도면 40–44 ↔ 27–32 % [카드 산술]) · ⚠ 압력 ×3.45 · 온도 · 시간 · 하중 방식이 동시에 다르다 · DEM (Franco CGMD) 은 변위 제어 20 ↔ 30 % + 4 ms 유지 · 제하로 최종 두께를 맞췄다 (밀도 일치 = 두께 일치 · 같은 정보) · 같은 논문 안 DEM 기공이 세 값 (보고 26.5 · 15 % ↔ Fig. 6 평균 0.43 · 0.31 [판독] ↔ 질량 보존 환산) — 우리 ε_sphere ↔ ε_union 과 같은 부류 · 압밀 앵커로 쓰지 않는다.
> 2026-11-10 추가 — `doerrer2021_single_crystal_nmc_lpscl_cathode_high_energy_density` (Doerrer 외, ACS Appl. Mater. Interfaces 13, 37809, 2021 · 실험 · 모델 없음) — 단결정 NMC83 (LiNbO₃ · D50 3.4 µm) + 볼밀링 Li₆PS₅Cl 1–5 µm + Super C65 = 70 : 27.5 : 2.5 wt% (≈ 45 : 51 : 4 vol% — LPSCl 1.64 · NMC 4.78 (SI 격자) · C65 2.0 가정 · 카드 산술) 를 분리막 분말과 함께 **500 MPa · 상온 한 번** 압밀.  ⛔ 상대밀도는 **하중 뺀 뒤 · 다이 밖 단면** 값이고 **측정법 · 분모 · 유지 시간 · 반복이 원문에 없다** · 압력별 · 조성별 표 없음.
> · **복합 양극 (결과 전 대조 후보 — 맞추지 않는다)**: SC 500 MPa → ≈ 0.90 (단면 SEM 문장 · SI Table S4 0.9) · 같은 공정의 PC-NMC811 (D50 5.9 µm) 50 / 250 / 500 MPa → 0.78 / 0.82 / 0.86 ("estimated" · SI Fig. S6) — 같은 500 MPa 에서 SC 가 4 %p 치밀.  `minnmann2021` (NCM622 + LPSCl · 380 MPa · 42 vol% = 70 wt% 에서 17 % · 평균 14 %) · `kim2023_mechanofusion` (계산 36.6–42.4 %) 과 나란히 놓으면 70 wt% 근처 복합 기공이 10–42 % 로 흩어진다 (압력 · 혼합 · 입경 · 연산자 · 분모가 다 다르다 — 판정 아님).  우리 단계 5 · 6 에서는 **하중 뺀 뒤 (단계 6)** 값과 견준다 · 같은 조성 점 (SE ≈ 51 vol% · C65 포함) 을 계산에 넣어야 견줄 수 있다.
> · **AM 파괴 · 전단 기전 (정성)**: PC 는 250 MPa 이상에서 1차 입자 파쇄 · 50 MPa 에서만 온전 · SC 는 500 MPa 에서도 파쇄 없음 [인쇄].  저자 기전 (p.3 · SI Fig. S7) = 단단한 NMC 가 움직이며 무른 LPSCl 에 전단을 전하고, **NMC 끼리 닿으면 상대 운동이 막혀 전단이 멈추고 다결정 응집체가 깨지기 시작** — 재설계 조건 R1 (AM 이동 · 하중 분담) · R6 (SE 형상 변형) · R7 (AM 파괴) 이 한 압밀 안에서 같이 일어난다는 실험 쪽 진술 (계산 · 값 없음).  관측량 후보 = AM–AM 접촉 하중 몫 ↔ SE 누적 전단 ↔ AM 응력.
> · **순수 LPSCl (랩 표준과 다른 문헌 값)**: SP · LP 상대밀도 25 / 250 / 375 / ≈ 500 MPa → 0.54 / 0.86 / 0.87 / 0.89 · 0.57 / 0.86 / 0.88 / 0.90 [판독 · 분모 · 측정 상태 미기재] (300 MPa 보간 기공 ≈ 14 / 13.5 %) · σ SP 0.46 → 1.46 · LP 0.36 → 3.10 mS/cm (본문 *"1.2 and 3"* 의 SP 1.2 는 ≈ 300 MPa 표지 값) · σ × R·A (SI Fig. S5) 가 압력에 무관한 두께 ≈ 0.9 mm 를 줘 σ(P) 를 고정 두께로 계산한 것으로 보인다 [카드 산술 · 같은 시료 가정] → 하중 아래 치수의 σ 로 쓰지 않는다.  ⚠ 지름 5 mm 펠릿의 벽 마찰이 음극 2.5 MPa 를 양극 ≈ 0 으로 끊는다 (SI Fig. S13 · 탄성 FEM · 마찰 계수 미기재) — 마찰 없는 옆면의 우리 계와 실험 펠릿의 압력 분포가 다를 수 있다.
> 2026-11-22 추가 — `kwon2024_low_resistance_dry_ptfe_lfp_thick_electrode` [Kwon24] (K. Kwon … P.J. Kim · T. Song · J. Choi, Small Sci. 4 (2024) 2300302 · 액체 LIB LFP 양극 · 압력 · 캘린더 조건 미기재 · 값 전이 금지) — 같은 LFP : Super P : 바인더 97 : 1 : 2 를 습식 (PVDF · 캘린더 뒤 2.1 g/cc) ↔ 건식 (PTFE · 2.3 g/cc) 로: Hg 기공 39.5 ↔ 38.2 % (SI 39.46 · 38.23) — 같은 조성이면 골격 밀도가 같아야 하는데 두 쌍이 함축하는 골격은 2.1/(1−0.395) = 3.47 ↔ 2.3/(1−0.382) = 3.72 g/cm³ [카드 산술] → Hg 기공과 명목 밀도가 한 골격으로 함께 맞지 않는다 (원인 미확인) · 단계 0 (기공 판정 기준 결과 전 등록) 에 측정법 · 분모 (진밀도) · 시료를 같이 적을 근거 · 압밀 앵커로 쓰지 않는다 (SE 없음 · 압력 0 건).
> 2026-11-23 추가 — `sun2026_fff_printing_extruded_filament_sph_dry_electrode_preprint` [Sun26FFF] (P. Sun · F. Fernandez · P. Vigneaux · A.A. Franco, ChemRxiv 2026 · 동료 심사 전 · 계산만) — 압력 없는 FFF 두 층 LFP 전극의 빈 곳 ε_v 38.59–40.15 % · BC 나노 공극 10 % 가정 포함 ε_tot 42.83–44.29 % (p.32 · 분모 = 탐침 외피 + 틈 채움 영역 V_Ω · 진밀도 아님) → 랩 표준 · 우리 값과 견줄 수 없다 · 쓸 것은 부피 규약 둘을 목적별로 나눈 원문 (*"The total reference volume, … obtained by summing the individual particle volumes, was used for material feed accounting and volumetric flux calculations. For geometric characterization, the occupied volume was determined from the union of particle envelopes, with overlapping regions counted only once."* p.10) = 우리 ε_sphere ↔ ε_union 을 연산자 등록에 함께 적는 근거 · 분해 몫과 가정 몫을 다른 열로 (ε_tot − ε_v = 0.1 φ_BC).

> 2026-10-14 추가 — **"LPSCl 진밀도 1.64" 계보 대조 4 편 (묶음 10-14b)** (`tron2023_lpscl_ccd_ambient_pressure` · `beutl2024_round_robin_coin_cell_sulfide_assb` · `wang2024_hot_pressed_lpscl_pressure_invariant_conductivity` · `larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity`) — 비교표 등재 2026-10-27:
> · **1.64 는 결정학 밀도가 아니다** — 결정학 산술 (Z = 4 · a ≈ 9.86 Å) 은 **1.86** [우리 산술].  Tron 2023 은 *"crystallographic density of 1.64"* 를 Doux 2020 에 귀속 (Doux 정본 카드는 TD **1.860**) · Beutl 2024 는 같은 1.64 를 Zhou 2019 · Tron 2023 에 귀속 (측정 없음) · Wang 2024 는 인용 없이 쓰고 자기 펠릿 1.66 · 1.69 가 그 값을 넘는다 (101–103 %) · Larson 2025 는 1.83 (XRD 계산 주장 · 인용원 Ohno SI 와 자기 XRD 판독은 1.86) 을 쓰고, 문헌의 1.63 을 *DFT 유래 · SEM 잔류 공극과 안 맞음* 으로 지목한다 — 그 펠릿에 1.64 를 대면 공극이 음수 (−6.6 %) 다.
> · **같은 조건 외부 점 (300–360 MPa · 냉간 · 다이 밖)** 의 공극, 1.64 기준 → 1.86 기준: Larson 300 MPa 2.4 → 14.0 % · Wang 300 MPa 13.5 → 23.8 % · Beutl 360 MPa 2.4–9.1 → 14.0–19.9 % · Tron 360 MPa ≈2–9 → 14–20 % [카드 산술].  **진밀도 선택이 공극을 ≈11 %p 옮긴다 — 세대 2 표적 창 (ε_union 10–13 % · 1.64 기준) 폭 3 %p 의 ≈4 배.**  1.64 기준 10–13 % = 겉보기 밀도 1.43–1.48 g/cm³ = 결정학 기준 21–23 % 다.
> · ⛔ 공극 % 를 나란히 놓을 때 **진밀도 값을 같이 적는다** (1.64 / 1.86 표지 없는 공극끼리는 비교하지 않는다) · 네 편 모두 **다압력 Heckel 점 없음** (성형압 하나) · σ 는 같은 밀도에서 접촉 상태만으로 ×36–96 (Larson) · 냉간 펠릿은 스택압 0 → 8 MPa 에 ≈20 배 (Wang) — DEM 망 (다이 안 접촉) σ 를 하중 제거 펠릿의 저압 EIS 와 직접 비교하지 않는다.  CL-94 (순수 SE 300 MPa 공극 표적) 는 **후보 보류 그대로** — 이 묶음은 분모의 근거이지 표적 값을 새로 정하지 않는다.

> 2026-11-10 추가 — `var2026_sulfide_se_mechanical_properties_local_indentation_pellet` (Var 외, J. Power Sources 668, 239292, 2026 · 실험 · 모델 없음) — 같은 재료 (Li₆PS₅Cl) 의 **입자 단위 나노압입 + 압력별 펠릿 밀도**.  ⛔ 밀도는 ~10 µm 분말 · **하중 뺀 뒤 · 몰드 안** (가압 중도 다이 밖도 아님) · 분모 1.87 g/cm³ (출처 미기재 — 랩 표준 1.64 와 다른 문헌 값) · 유지 시간 미기재 · 경도는 1 mN · 0.5 s 압입 값.
> · **펠릿 밀도**: 100 / 220 (그림 표지는 200) / 400 MPa → d 0.68 / 0.73 / 0.78 [인쇄] = 벌크 1.27 / 1.37 / 1.46 g/cm³ [카드 산술] (300 MPa 보간 ≈ 1.41).  위 10-14 묶음과 벌크 밀도로 나란히 놓으면 `wang2024` 냉간 300 MPa 1.42 · `lee2025` 가압 중 300 MPa 1.40 (그 분모를 글자 그대로 쓸 때) 와 같은 높이이고 `larson2025` 1.60 · `tron2023` 1.55–1.60 (360 MPa) 보다 낮다.  분모별로 읽으면 1.87 기준 기공 32 / 27 / 22 % · 1.64 기준 22.5 / 16.8 / 11.1 % (300 보간 ≈ 14 %) [카드 산술].  같은 재료 · 가까운 입경인 `faka2026` 11 µm 가압 중 (69.2 / 74.0 / 77.5 / 80.3 % @ 0.1 / 0.2 / 0.3 / 0.4 GPa) 과 1–2.3 %p 안 (분말이 달라 일치의 증거로 쓰지 않는다).
> · **"작은 SE 가 더 잘 치밀화된다" 를 이 논문으로 인용하지 않는다**: 초록은 그렇게 쓰지만 Li₆PS₅Cl 의 입경별 밀도 자료가 없다 (근거 = 재료가 다른 Li₃YBr₂Cl₄ 0.85 @ 400 MPa 와 해석식) — 같은 재료의 가압 중 자료 (`faka2026`) 는 반대 순서 (300 MPa 에서 40 µm 87.1 % > 4 µm 73.7 %).
> · **입자 경도 · 탄성률**: H 545 → 665 MPa (성형압 100 → 400 MPa · ~10 µm) · 1 µm 780 · < 1 µm 870 MPa · E_r 15.3 → 24.0 GPa (E ≈ 21 GPa, 카드 산술 · ν 0.37 가정) — `lee2025` 의 H 1.41 GPa (8 mN · 치밀 펠릿) 의 0.4–0.6 배 · `larson2025` 냉간 0.72 GPa (100 mN) 와 같은 자릿수.  Li₆PS₅Cl 경도가 카드에 따라 0.55–1.41 GPa (2.6 배) 다 — MPM σ_y (0.30 GPa · Hencky 편차 변형 문턱) 와 견줄 환산 규칙을 등록할 때 하중 · 부하 / 유지 시간 · 시료 밀도를 같이 적는다 (이 논문은 σ_y 환산을 하지 않았고 카드도 하지 않았다).
> · **완전 소성 접촉 압밀 식은 ≈ 3 배 과소**: P/H = d²(d − d₀)/(1 − d₀) (d₀ 0.64 · H 600 MPa) 가 주는 31 / 80 / 142 MPa ↔ 실제 100 / 200 / 400 MPa (자료 ÷ 식 = 3.2 / 2.5 / 2.8, 판독 + 카드 산술).  저자 설명 = 접촉이 탄소성 천이 구간 (소성 지수 3E_r a/(HR) ≈ 12 ≪ 100) · 우회 = 접촉 압력에 배수 3 (*"only a crude approximation"* · 맞춘 값 1 개 · 자료 3 점).  이 식은 `arzt1982` 의 냉간 압밀 한계 (f/a = 3σ_f) 와 3–5 % 안에서 같은 수 [카드 산술] → **접촉 평균압을 H 로 두는 항복 캡 접촉 (후보 C′) 은 이 밀도 구간 (d 0.68–0.78) 에서 무르게 나올 수 있다** 는 실험 쪽 숫자 하나 (원인이 접촉 영역 하나인지는 미분리 — d₀ 가정 · 재배열 · 하중 뺀 뒤 회복 · 측정 시간이 함께 섞인다).  `mesarovicfleck2000` 의 경계 (완전 소성 진입 ≳ 50–100 · 유한 변형 진입 a/R₀ ≳ 0.06–0.16) 로 보면 d ≈ 0.8 의 접촉 (a/R₀ ≥ 0.2) 은 작은 변형 접촉 법칙의 범위 밖이다 [카드 산술].
> · **점소성 = 우리 DEM · MPM 에 없는 물리**: 2 mN 유지 120 s 에 압입 깊이 ≈ 350 → 482 nm (+38 % · 끝에서도 ≈ 0.4 nm/s) · 10 mN 유지 20 s 에 +10 % [판독] — 실험 밀도는 유지 시간과 함께 적고, 속도 무관 모델 결과에는 "유지 중 치밀화 미포함" 한정어를 붙인다.
> · **하중 뺀 펠릿의 σ**: 측정압 10 → 150 MPa 에 0.46 → 1.43 mS/cm (3.1 배 · 성형압 360 MPa · SI 그림 판독) · 성형압 180 → 900 MPa 의 이득은 측정압 ≥ 75 MPa 에서만 +14–20 % — 10-14 묶음 (`wang2024` · `larson2025`) 과 같은 결론 (망 σ 를 하중 뺀 펠릿의 저압 EIS 와 직접 견주지 않는다).  ⚠ 탈압 때의 치수 회복 · 가압 중 밀도는 이 논문에 없다 (언로딩 트랙의 대조점 아님).

> 2026-11-10 추가 — `papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation` (Papakyriakou 외, J. Power Sources 516, 230672, 2021 · 실험 · 모델 없음) — 같은 재료 (Li₆PS₅Cl) 의 **글러브박스 온도 가변 (−40 → 300 °C) 나노압입** (`var2026` · `larson2025` · `yano2026` 이 인용하는 원전).  ⛔ 시편 = **열간 가압 (240 °C · 360 MPa · 2 h) 펠릿의 건식 연마면** · 상대밀도 91 % (분모 · 측정법 미기재 — 랩 표준 1.64 와 견줄 수 없다) · 하중 2 mN 하나 · 깊이 ≈ 0.2 µm · 부하 0.5 s · **상온 값은 그림 판독 (벡터 경로)** · 분말 압밀 · 탈압 · 파괴 인성 · σ_y 환산 · 기공 보정 없음.
> · **경도 · 탄성률 (위 var2026 줄과 나란히)**: 25 °C H 1.87 ± 0.37 GPa · E_r 33.8 ± 5.7 GPa [판독 · 12 점] (본문 인쇄는 E_r 42.1 (−40 °C) → 29.4 GPa (300 °C) 뿐) — `var2026` 0.55–0.67 GPa (1 mN · 냉간 펠릿 꼭대기) · `larson2025` 0.72 / 0.78 (100 mN · 냉간 / 150 °C 열간) · `lee2025` 1.41 (8 mN · 치밀 펠릿) 과 합치면 **같은 Li₆PS₅Cl 의 경도가 0.55–1.87 GPa (3.4 배)** 다.  MPM σ_y (0.30 GPa · Hencky 편차 변형 문턱) 와 견줄 환산 규칙을 등록할 때 하중 · 깊이 · 시편 상태 (열간 / 냉간 · 밀도 · 연마) 를 같이 적는다 · Stage-E 의 Tabor 면적 (A = F/H) 도 H 를 어느 값으로 두느냐에 따라 3.4 배까지 달라진다 [카드 산술].  이 논문은 σ_y 환산을 하지 않았고 카드도 하지 않았다.
> · **속도 무관 가정의 크기**: 2 mN 유지 크리프의 응력 지수 n 21.3 ± 3.7 (25 °C · 12 점 · 판독) → 변형률 속도 10 배당 접촉 응력 ≈ 11 % [카드 산술 10^(1/n)] · 대표 곡선은 150 s 유지에 +13.9 nm (깊이의 7 %) · 접촉 응력 −11 % (σ_eff/σ₀ 0.888).  잰 구간은 10⁻⁴–10⁻³ s⁻¹ 한 자릿수 — "점소성 미포함" 한정어 옆에 이 크기와 구간을 적는다.  카드 사이의 경도 차 (0.67 ↔ 1.87 GPa 는 둘 다 부하 0.5 s · 1.41 ↔ 1.87 을 속도로만 내려면 2.6 자릿수) 는 속도로 설명되지 않는다 → 시편 상태 · 압입 크기가 더 크게 갈린다.  원문 결론 = n ≫ 2 · 활성화 부피 3.6 × 10⁻²⁸ m³ (0–80 °C) 라 확산이 아니라 전위 지배 · tan δ < 0.03 (25 °C · 판독) 로 탄성 손실은 작다.
> · **접촉 소성비 0.642 의 출처**: `yano2026` 의 EEPA 입력 (LPSCl–LPSCl λp 0.642 · 그 논문 ref 50 = 이 논문) 은 이 논문 Fig. 4a 의 25 °C 대표 하중–변위 곡선 한 개의 잔류 깊이 ÷ 최대 깊이 (127.7 / 198.9 nm = 0.642 [판독 + 카드 산술]) 와 같은 수다 — 구–구 접촉 실험값이 아니라 Berkovich 2 mN 압입의 깊이비.  같은 곡선의 깊이 회복 36 % · 제하 일 ÷ 부하 일 0.33 은 U3 (눌렀다 떼기) 의 실험 쪽 모양 (수치 표적 아님).
> · **온도**: H 는 25 · 60 · 100 °C 에서 1.87 · 2.15 · 2.01 GPa 로 오차 안에서 같고 300 °C 에서만 1.21 GPa · E_r 은 60 → 100 °C 에 36.0 → 29.1 GPa [판독] — 온간 가압 (60–100 °C) 의 치밀화 이득을 "경도 저하" 로 설명하지 않는다.  ⚠ 80 °C 위는 < 0.1 ppm 에서도 표면이 산화했다는 저자 진술 (크리프 지수가 그 위에서 오른다) · −40 °C 에서 준정적 E_r 과 저장 탄성률의 LPSCl ↔ LSPS 대소가 그림끼리 반대 [판독].
> · ⚠ 다른 카드가 이 논문 값으로 옮긴 "28.5 ± 3.5 GPa" (`var2026` 원문 p.3) · "30 GPa" (`larson2025` 카드가 [인쇄] 로 옮긴 값 — 그 원문은 이번에 다시 열지 않았다) 는 이 논문에 그 숫자로 인쇄돼 있지 않다 (25 °C 판독 33.8 · 인쇄 42.1 / 29.4) — 인용할 때는 온도와 "환산 탄성률" 임을 같이 적는다.

> 2026-12-27 추가 — `vazquezmercado2026_granular_creep_strain_rate_lpscl_separator_dem_xct` [Vaz26] (J. M. Vazquez Mercado · F. D. Cúñez · A. Nuhu Bage · F. Shen · D. Y. Parkinson · M. C. Tucker · Q. H. Tu, *Small Methods* 10, e70697 (2026) · DOI 10.1002/smtd.70697 · 실험 + DEM (LIGGGHTS · Hertz + SJKR)) — **누르는 속도 · 유지 시간을 모델에 넣을 근거로는 모자라다 → 지금은 넣지 않는다.**  바꾼 속도는 첫 압밀이 아니라 500 MPa 15 분을 겪고 뺀 Li₆PS₅Cl 펠릿을 ≈10 MPa (변형 10 %) 로 **다시** 눌렀다 뺄 때의 것이고, 첫 누름은 모두 6.7 × 10⁻² s⁻¹ 다.  여기의 "granular creep" 은 입자끼리의 재배열이고, 위 두 덩이의 압입 크리프 (입자 자체의 점소성) 는 서론에서 인용만 할 뿐 재거나 계산에 넣지 않았다.
> · 원문 [본문 p.8–9 · 11 MPa 로 누른 채 잼 · 시료 수와 ± 의 뜻 없음 · Li ⌀3.175 mm 셀을 펠릿 ⌀6.35 mm 넓이로 셈해 전도도 절대값은 많게는 ≈3 배 작을 수 있음 [카드 산술 · 둘레 절연 가정] → 비만 봄]: 다시 누름 5.5 × 10⁻⁵ · 2.8 × 10⁻⁴ · 1.4 × 10⁻³ s⁻¹ · 다시 누르지 않은 대조의 차례로 전도도 1.60 ± 0.23 · 1.33 ± 0.07 · 1.05 ± 0.07 · 1.34 ± 0.09 mS/cm · 임계 전류 밀도 2.98 ± 0.99 · 0.96 ± 0.23 · 0.91 (± 없음) · 0.83 ± 0.47 mA/cm² (이쪽은 Li 넓이 기준 [카드 산술]) → 임계 전류는 가장 느린 것 하나만 다르고 (그림의 느린 셀은 단락 꼴이 없어 하한일 수 있음), 빠르게 다시 누르면 전도도가 대조보다 낮다.  500 MPa 유지 2 시간 (압력이 저절로 줄어드는 유지 · 값 하나씩) 은 0.75 mA/cm² · 68 Ω cm² 로 대조 (71.8 Ω cm²) 와 뚜렷한 차가 없다 — `korjus2025_…` 의 510 MPa 30 분 유지에 전도도가 안 변한 것과 방향은 같다 (그쪽은 누른 채 · 이쪽은 빼고 셀을 짜 11 MPa 에서 잰 값).  다만 그쪽 XCT 에서는 유지 중에도 입자 단위 치밀화가 이어져, 전도도가 그대로라는 것이 밀도도 그대로라는 뜻은 아니다.
> · **치밀해졌다는 자료**: 실험의 밀도 · 기공 숫자는 없다.  XCT · SEM · 두께의 방향은 저자 쪽이지만 정성이다.  XCT 는 대조와 느린 시료 하나씩 (300 MPa 시료 · 화소 0.65 µm 로 기공을 못 가른다고 저자가 적음) 이라 속도 비교가 아니다.  다시 누름이 남긴 겉보기 변형은 세 속도에서 1.45–1.52 % 로 같다 [판독 Fig. 4a · 장치 눌림을 뺐다는 말이 없어 밀도가 같다는 증거도 아님].
> · **DEM 쪽**: 뺀 뒤 기공 0.371 (범례 5E-6 s⁻¹) ↔ 0.380 (1E-3) · 처음 ≥0.389 (높이 방향 안쪽 평균 · 처음 값은 그림 축에서 잘려 하한) [판독 Fig. 2c · S1].  ⛔ 범례의 속도를 실제 속도로 읽지 않는다 — 입자의 평균 수직 속도가 10⁻⁴–10⁻¹ m/s [판독 Fig. 2d] 라 층 높이 ≈71 µm (입자 수와 지름으로 셈) 로 나누면 ≈1.4–1400 s⁻¹, 곧 범례의 10⁵–10⁶ 배이고, 시간 간격 20 ps 로 범례대로 가려면 10¹²–10¹⁵ 단계가 든다 [카드 산술].  시간이나 질량을 늘렸다는 말은 원문에 없다.  접촉에 시간 항이 없고 점착 (CED 0.01 J/m³) 은 입자 무게의 1/100 쯤이라 [카드 산술] "점착 · 크리프를 넣은 DEM" 의 근거로도 쓰지 않는다.
> · 우리 값과 견준 줄 [판정 안 함]: 저쪽 DEM 의 순수 SE 기공 37–39 % (탄성 Hertz · 500 MPa 를 겪고 뺀 뒤로 읽음 [카드 해석 · 뺀 과정은 원문에 없음]) ↔ 우리 순수 SE DEM ≈10 % (ε_union · 300 MPa · 누른 채) · 랩 표준 10–13 % (1.64 g/cm³) — 상태가 달라 크기는 견주지 않고, 이력이나 소성이 없는 접촉에서는 눌린 상태가 남지 않는다는 본보기로만 둔다.  우리 DEM · MPM 도 속도 무관이라 "유지 중 치밀화 미포함" 한정어는 그대로다.  크기 어림: 크리프 응력 지수 n ≈ 21.3 (위 줄 · 입자 쪽 · 열간 가압 펠릿) 이면 속도 25 배에 유동 응력 1.16 배 → 기공 ≈1 %p, 아래 제안의 두 속도 (≈1200 배 · n 을 잰 구간 밖) 면 ≈2 %p [카드 산술 · 자릿수만 · 분모 미상인 다른 카드의 압력–기공 기울기를 씀].
> · 우리 쪽 (정하려면 잴 것): 300 MPa **첫 누름**을 속도 둘 (≈6 × 10⁻² · 5 × 10⁻⁵ s⁻¹) 과 하중 유지 셋 (1 분 · 15 분 · 2 시간) 으로 하고 장치 눌림을 뺀 누른 채 두께를 잰다 → 기공 차가 되풀이 오차의 2 배를 넘으면 맞춤 표적을 속도 · 유지 조건마다 나누고, 시간 항은 가리려는 기공 차를 먼저 적어 견주어 정한다 [제안].  DEM 한계: 구 모양 가정만 말함 (p.4) · 소성: 접촉점 소성을 말하면서 (p.2) 계산은 탄성이고 까닭은 말 없음.

> 2026-12-27 추가 — `herbert2024_oxysulfide_glass_se_nanoindentation_length_scale_rate_creep` [Herb24] (E. G. Herbert · Y. Zhang · T. A. Yersak, *J. Mater. Res.* 39 (20), 2856–2871 (2024) · DOI 10.1557/s43578-024-01430-5 · 실험 · 계산 없음) — **상온에서 크리프한다는 유리 자료지만 유지 단계의 물성으로는 쓰지 않는다 → 시간 항은 지금은 넣지 않는다** (위 [Vaz26] 줄의 결론 그대로).  ⛔ 재료 = 70Li₂S·(30−x)P₂S₅·xP₂O₅ (x 0 · 2 · 5) **용융 급랭 비정질 덩어리** (Li₆PS₅Cl 아님 · 가루 펠릿 아님) · 시료 밀도 · 기공 · 온도 숫자 없음.
> · **크리프**: Berkovich 로 깊이 1 µm 까지 누르고 하중을 그대로 30 초 → 깊이 +50.1–85.9 nm (5–8.6 % · 조성 셋 × 속도 0.025 · 0.05 · 0.1 s⁻¹ · 조건마다 16 번) [본문 Table 1 · 열 흐름을 보정하지 않았고 크기도 적지 않음].  산소를 넣으면 *"albeit marginally"* 는다고 저자가 적었다 (p.11).  저자는 응력 지수 n (변형률 속도 ∝ 응력ⁿ) 을 재지 않았다.  정상 상태 멱법칙을 가정해 풀면 n ≈ 22–32 (넓이를 접촉 깊이로 셈) · 29–44 (전체 깊이로 셈) 이고, 조성마다 세 속도가 표준편차 안에서 비슷한 n 으로 모인다 [카드 산술 · 시작 속도의 정의만으로 두세 배가 갈리고, 적히지 않은 열 흐름이 0.33 nm/s 면 19–57 로 넓어져 자릿수만].
> · **속도 무관 가정의 크기에 보탬**: 위 `papakyriakou2021_…` 의 Li₆PS₅Cl n 21.3 ± 3.7 과 같은 자릿수다 (재는 법이 달라 재료 차이로 읽지 않는다) → 입자 쪽 유동 응력은 속도 10 배에 5–11 % [카드 산술 · 열 흐름 0 가정].  "경도 H 가 속도에 둔하다" 는 저자의 관찰과 크리프는 어긋나지 않는다: 이 n 이면 속도 네 배에 H 는 3–6.5 % 만 바뀐다.
> · **경도 → 항복**: 저자의 H/3 = 267 MPa 는 산소를 넣은 유리 (P₂O₅ 5 mol%) 의 깊이 100 nm 경도 0.8 GPa 하나에서 나왔고, 3 으로 나누는 가정이 유리에 맞지 않는다고 저자가 적었다.  저자는 이 값을 변형 8 % 유동 응력의 아래 끝으로 보면서, 굳어지는 기전이 있으면 처음 항복보다는 크게 높을 수 있다고도 적었다 (p.10).  400 nm 아래는 넓이를 셈하는 두 법이 서로 안 맞고, 200 nm 보다 얕으면 누르는 속도도 제어되지 않았다 (p.7 · p.11).  깊이 (100 nm–1 µm) 와 구속 계수 (경도 ÷ 유동 응력 · 1.07–3.2) 를 고르기에 따라 0.25–1.2 GPa 다 [카드 산술] → 우리 MPM σ_y 0.30 GPa 가 이 띠의 아래쪽에 드는 것은 **검증이 아니다**.  E 27.5–30.0 GPa (ν 0.2 가정) 는 같은 70:30 유리의 `mcgrogan2017_…` 18.5 GPa (ν 0.3 가정) 보다 ν 를 맞춰도 1.45 배 높고 [카드 산술 · 70:30 끼리], 까닭은 정해지지 않았다 (저자도 다 풀이하는 것은 범위 밖이라 적음 · p.4).
> · 우리 값과 견준 줄 [판정 안 함]: 우리 DEM · MPM 은 속도 무관이라 유지 중 변화가 0 이다.  [Vaz26] 줄의 어림 (속도 25 배에 기공 ≈1 %p · 1200 배에 ≈2 %p) 에 유리의 n 24 (접촉 깊이 기준) · 42 (70:30 · 전체 깊이 기준) 를 넣으면 ≈0.9 · 0.5 %p 와 ≈1.9 · 1.1 %p 로 자릿수가 같다 [카드 산술 · 분모 미상인 다른 카드의 압력–기공 기울기 · 1200 배는 잰 속도 구간 밖].  랩 표준 순수 SE 10–13 % (1.64 g/cm³) 의 띠 폭보다 작지만 무시할 크기는 아니므로 "유지 중 치밀화 미포함" 한정어를 그대로 두고, 정할 자료는 위 [Vaz26] 줄의 첫 누름 속도 · 유지 시험이다.
> · DEM 한계: 말 없음 · 소성: *"cannot be accurately described or modeled using a single self-limiting threshold in stress"* (p.6 · 유리) · 탈압: 압입을 뺀 뒤 남은 깊이 비 ≈0.72 뿐 (입자 규모 · 펠릿 아님).

> 2026-12-27 추가 — `athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation` [Athan22] (C. E. Athanasiou · X. Liu · M. Y. Jin · … · H. Gao · B. W. Sheldon, *Cell Rep. Phys. Sci.* 3, 100845 (2022) · DOI 10.1016/j.xcrp.2022.100845 · 광유 속 압입 + 유한요소 · DEM 없음) — **시간 항을 넣을 까닭 (하중을 묶은 채 흐른다) 은 되지만 넣을 값은 아니고, 변위를 묶은 응력 이완은 재지 않았다 → 시간 항은 지금은 넣지 않는다** (위 [Vaz26] · [Herb24] 줄의 결론 그대로).  ⛔ 재료 = 70Li₂S–30(P₂S₅ · B₂S₃ · SiS₂ · 비율 없음) **용융 급랭 비정질 덩어리** (Li₆PS₅Cl 아님 · 가루 펠릿 아님) · 밀도 · 시험 온도 · 열 흐름 보정의 말 없음.
> · **법칙**: σ/Y = (1 + ε̇/D)^(1/n) (σ = 유동 응력 · ε̇ = 소성 변형률 속도 · Y = 한없이 느릴 때의 항복 0.20 GPa · D 0.0008 (단위 없음 · 아래에서는 s⁻¹ 로 읽음) · n 4 · 영률 E 10 GPa) [본문 Table 1 · 22 mN 유지 20 초 곡선 하나에 맞추고 65 초 곡선으로 견줌 · 상수가 하나로 정해진다는 말은 원문에 없음].  이 n 은 위 줄들의 멱법칙 n (ε̇ ∝ σⁿ) 과 정의가 다르다: 국소 멱지수로 바꾸면 10⁻⁴ s⁻¹ 에서 36, 10⁻² 에서 4.3 이고, 유동 응력은 10⁻⁴ → 10⁻³ 에 +19 %, 10⁻³ → 10⁻² 에 +57 % 커진다 [카드 산술].
> · **잰 것** [판독 Fig. 3]: 하중 유지 20 초에 깊이 1.22 → 1.32 µm (+8 %), 65 초에 1.26 → 1.41 µm (+11 %).  부하 0.7 → 2.0 mN/s 에 같은 깊이의 힘 +7 % 지만, 같은 1.0 mN/s 로 적힌 곡선끼리도 7–10 % 다르므로 이것으로는 식을 지지도 부정도 못 한다.  하중을 거의 다 뺀 채 ≈30 초 두면 유지 중 늘어난 깊이의 0.3–0.6 배가 되돌아온다.  저자의 결론 (이 시험의 시간 범위에서 주로 점소성 · p.4 · p.11) 은 남지만, 유지 깊이를 모두 점소성으로 읽지 않는다.  `kalnaus2023_…` 이 이 논문을 "relaxation" 으로 옮긴 것은 이 깊이 회복이지 응력 이완이 아니다.
> · **값을 옮기지 않는 까닭**: E 10 GPa 는 높이 10 µm 바탕의 유한요소 맞춤 값이라 그 모델 안에서는 제하 곡선도 되살아나지만, 같은 제하 기울기를 반무한체로 풀면 ≈16–21 GPa 다 [카드 산술 · Oliver–Pharr · 이상 Berkovich 넓이 · 자국 둘레가 솟으면 더 낮아짐 · ν 0.3] → 유리의 영률로 옮기지 않는다 (`mcgrogan2017_…` 는 18.5 ± 0.9).  같은 속도로 적힌 그림 1 과 그림 3 의 하중이 깊이 1 µm 에서 1.3–1.8 배 다르고 그림 3 의 시료 이름이 없다 [판독].  그림 2D 의 균열 자료 (c^1.5/P · c 균열 길이 · P 하중) 는 11.2 · 14.0 · 15.0 N 이 그림 2C 와 하중 짝이 어긋난다 (어느 쪽이 맞는지는 원문에 없음 · 하중이 클수록 균열이 긴 2C 를 쓴다 · 유지 15 → 1200 초에 11–18 % 길어지는 것은 어느 쪽이든 남는다).  파괴 인성 ~0.25 MPa·m^½ 는 저자가 *"not a general material property"* 라 적었다 (p.11).
> · 우리 값과 견준 줄 [판정 안 함]: 우리 DEM · MPM 은 속도 무관이라 유지 중 변화가 0 이다.  MPM σ_y 0.30 GPa 가 이 논문의 0.20 과 `shi2026_…` (같은 꼴의 식 · LPSCl) 의 0.35 사이에 드는 것은 재료 · 정의 · 속도가 다른 값을 늘어놓은 것이라 **검증이 아니다**.  위 [Vaz26] 줄의 두 속도 쌍에 멱법칙 대신 이 식을 넣으면 유동 응력의 비가 25 배에서 1.16 → 1.27, 1200 배에서 1.39 → 2.9 로 커진다 [카드 산술 · 유리 상수 · 느린 쪽 5 × 10⁻⁵ s⁻¹ 은 잰 구간 밖이고 이 식에서는 이미 정적 항복].  기공으로는 옮기지 않는다 (1200 배 쪽은 압력–기공 기울기를 잰 폭 (압력 두 배) 밖까지 늘려야 하고, 비도 상수에 따라 크게 흩어진다).  근거가 이 비뿐이므로 "유지 중 치밀화 미포함" 한정어 옆의 어림 1–2 %p 는 위 끝으로 단정하지 않는다고만 적는다.  크기는 [Vaz26] 줄의 첫 누름 속도 · 유지 시험으로 LPSCl 에서 재야 한다.
> · DEM 한계: 말 없음 · 소성: 압입 곡선에서 경도와 영률을 바로 못 얻어 유한요소로 되맞춤 (맞춘 값 넷 · 곡선 하나 · 기전은 *"still unclear"* p.5) · 탈압: 압입을 뺀 뒤의 깊이 회복뿐 (펠릿 아님).

> 2026-12-27 추가 — `baranowski2016_li3ps4_nanoindentation_ultrasonic_modulus_porous_pellet` [Baran16] (L. L. Baranowski · C. M. Heveran · V. L. Ferguson · C. R. Stoldt, *ACS Appl. Mater. Interfaces* 8, 29573–29579 (2016) · DOI 10.1021/acsami.6b06612 · 광유 속 나노압입 + 초음파 · 계산 없음) — **EEPA 소성비 λp 0.70 ([Yano23] · [Yano24] 의 Li₃PS₄ 값) 의 출처로 인용되지만, 이 논문에는 0.70 도 소성비도 인쇄돼 있지 않다.**  ⛔ 재료 = 결정질 β-Li₃PS₄ 냉간 가압 펠릿 (Li₆PS₅Cl 아님) · 상대밀도의 분모 1.87 g/cm³ · 누르기를 마치고 꺼내 잰 값 · 푸아송비 0.29 는 다른 논문의 계산값.
> · **소성비 되짚기** [판독 → 카드 산술 · Berkovich 로 500 nm 까지 누른 곡선]: 0.70 을 주는 셈이 여럿이고, 인용한 두 논문이 계산법을 적지 않아 고르지 않는다.  남은 깊이 ÷ 최대 깊이는 초록 그림의 곡선 하나 (펠릿 · 유지 시간 설명 없음) 에서 0.70–0.73, 본문 Fig. 3b 의 네 곡선 (상대밀도 80 % · 30 초 유지) 에서 0.78–0.85 다.  이 0.70 은 끝점을 하중이 평평해지는 기준선으로 잡은 값이고, 위 `papakyriakou2021_…` 줄의 0.642 (LPSCl) 처럼 봉우리 하중의 1 % 로 잡으면 0.73 이다.  1 − (부하 끝 기울기 ÷ 제하 처음 기울기) 로도 초록 그림 0.65–0.72 · Fig. 3b 0.64–0.79 · LPSCl 0.64–0.65 (직선 맞춤만) 가 나온다.  지수 1.5 를 넣은 셈 둘도 Fig. 3b 의 곡선을 고르면 0.70 을 준다 (카드 §4-B).
> · **깊이비를 λp 로 그대로 넣은 것이라면** 뜻이 어긋난다 [카드 산술]: EEPA (지수 1.5 · λp = 1 − 누를 때 강성 ÷ 뺄 때 강성) 의 남은 겹침 비는 λp^(2/3) 라 0.70 → 0.79, 0.642 → 0.74 가 남는다.  깊이비를 재현하려면 0.59 · 0.51 이다.
> · **탄성** [본문 Table 1 · 상대밀도 58 · 67 · 80 % = 74 · 148 · 296 MPa (1 · 2 · 4 톤 ÷ 지름 13 mm [카드 산술]) · 120 초]: 압입 영률 4.53 · 8.74 · 12.07 GPa · 초음파 **체적탄성률** 3.49 · 5.01 · 9.80 GPa (이 펠릿들의 실제 상대밀도는 59–62 · 66–67 · 83–85 %) = 영률 4.40 · 6.31 · 12.35 [카드 산술 · 푸아송비 0.29].  초록의 "bulk 10–12 · shear 5–6 GPa" 는 체적탄성률 9.8 과 영률 12.1 을 이은 범위로 읽혀 (저자는 유래를 적지 않음) 옮기지 않는다 (둘을 체적탄성률로 바꾸면 9.6–9.8 · 전단은 4.7–4.8 [카드 산술]).  기공 0 의 체적탄성률 16.0 ± 2.7 GPa 는 기공 15–41 % 자료의 외삽이고 맞춤 식에 따라 13.9–18.8 이다.
> · **변위를 묶은 이완** (위 [Athan22] 줄이 없다고 적은 것) [판독 Fig. 3b · 저자는 결과로 다루지 않음]: 깊이 500 nm 를 30 초 묶으면 누르는 힘이 18–27 % 준다 (곡선 넷 · 하나는 끝이 가려져 어림).  기공에 든 광유가 빠지는 몫과 가를 수 없고 펠릿 전체의 이완도 아니므로, 시간 항을 지금은 넣지 않는다는 위 결론은 그대로다.
> · 우리 값과 견준 줄 [판정 안 함]: 우리 DEM 은 SE–SE 이력 비 k₂/k₁ = 5 (뺄 때 ÷ 누를 때의 강성) 인 직선 이력이라 접촉 겹침의 80 % 가 남는다 (1 − 1/5) ↔ 압입 깊이비 LPSCl 0.642 · Li₃PS₄ 0.70–0.85.  앞은 구–구 접촉의 겹침, 뒤는 뾰족한 압자의 깊이라 정의가 다르고, 곡선과 끝점을 고르는 데 따라 80 % 의 위도 아래도 되므로 **덱의 5 를 받치는 자료로 쓰지 않는다**.  E 12 GPa (기공 20 % 급 · 다른 재료) 도 압밀에 맞춘 연화값 DEM 1.35 · MPM 1.53 GPa 를 받치지 않는다.  DEM 한계: 말 없음.

> 2026-12-27 추가 — `perrenot2024_amorphous_li3ps4_room_temperature_sintering_pressure_hold_time_fibsem` [Perrenot24] (P. Perrenot · A. Fauchier-Magnan · … · C. Villevieille, *Adv. Funct. Mater.* 34, 2310739 (2024) · DOI 10.1002/adfm.202310739 · 실험 · 계산 없음) — **펠릿에서 유지 시간을 바꿔 기공을 잰 자료지만 시간의 몫은 정해지지 않는다 → 시간 항은 지금은 넣지 않고, "유지 중 치밀화 미포함" 한정어 옆의 어림 1–2 %p 는 위 [Athan22] 줄대로 위 끝으로 단정하지 않는다고만 적는다.**  ⛔ 재료 = 볼밀한 비정질 75Li₂S·25P₂S₅ (수 기준 D50 2.5–4 µm · Li₆PS₅Cl 아님) · 상온 일축 · ⌀7 mm · 약 30 mg · 누르는 속도 없음.
> · **기공** (유지 10 분 → 15 시간 · 조건마다 값 하나): 무게와 두께로 셈한 값 (분모 1.88 g/cm³ · 두께는 셀 조립 뒤 측정 앞 · 누른 채인지 안 적힘) 은 255 MPa 15.2 ± 1.2 → 11.6 ± 1.2 % (−3.6 ± 1.7 %p), 510 MPa 1.1 ± 1.4 → 1.1 ± 1.4 % [본문 Table S1].  FIB-SEM (셀에서 꺼낸 펠릿 · 한 변 20 µm 상자 하나씩) 은 10.5 → 10.0 %, 3.5 → 2.4 % [본문 Table 1].  3.6 %p 가 유지 시간의 효과인지 펠릿 차인지 못 가른다: ± 는 도구 오차뿐이고, 시료 수와 무게가 시료마다 단 값인지는 안 적혀 있고, 255 MPa · 15 시간의 측정 앞 전도도가 Table 2 와 Fig. S9 에서 달라 두께로 옮기면 기공이 약 5.7 %p 갈린다 [카드 산술].  510 MPa 의 1.1 % 는 FIB-SEM 값보다도 낮아 무게 기공의 절대값은 쓰지 않는다 [카드 해석].
> · **저자의 말은 자리마다 다르다**: 시간은 전체 기공을 바꾸지 않는다 (p.4 · FIB-SEM) ↔ 전체 기공 (그 크기) 과 이어짐에 영향을 준다 (p.13 결론 · 긴 유지를 권함).  FIB-SEM 상자는 255 MPa 에서 기공 부피의 약 90 % 가 큰 기공 한둘이라 (p.6) 0.5 %p 를 가르지 못하고, 이어짐이 끊긴 것은 510 MPa 한 쌍에서만 보였다.
> · **전도도는 유지 시간에 늘지 않았다** (25 °C · 만들 때의 압력으로 닫은 셀 · 셀 수와 오차 안 적힘): 0.36 → 0.32 (255 MPa), 0.30 → 0.29 mS/cm (510 MPa) [본문 Table 2 · 측정 앞 두께로 셈한 값 · 표 설명문의 이름표는 본문과 반대 · Fig. S9 는 0.36 → 0.30, 0.32 → 0.29].  255 MPa 셀은 묶어 둔 15 일 뒤 두께가 크게 바뀌었고 저자는 압밀이 이어질 수 있다고 본다 (p.10 · 줄어든 쪽이라는 것은 Fig. S9 의 앞 · 뒤 전도도에서 읽음).  두께 값과 셀 압력이 없고 −30–50 °C 온도 훑기가 섞여 상온 유지의 크기로 옮기지 않는다.
> · 우리 값과 견준 줄 [판정 안 함]: 우리 DEM · MPM 은 속도 무관이라 유지 중 변화가 0 이다.  랩 표준 순수 SE 10–13 % (300 MPa · 분모 1.64 g/cm³) 와 이 논문의 기공은 재료 · 압력 · 분모가 달라 크기를 견주지 않는다.  쓸 것은 방향뿐이다: 덜 눌린 쪽에서는 유지 시간에 따라 기공이 다를 수 있으므로 실험 표적 옆에 유지 시간과 두께를 잰 때를 적어 둔다 [제안].  크기는 [Vaz26] 줄의 첫 누름 속도 · 유지 시험으로 LPSCl 에서 재야 한다.
> · DEM 한계: 말 없음 · 소성: 말 없음 (*"the sintering is a slow governing process"* p.6 · 여기의 sintering 은 상온 압밀이고 목 자람이나 확산의 자료는 없음) · 탈압: 되돌아옴 없음.

> 2026-11-12 추가 — `mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation` (McGrogan 외, Adv. Energy Mater. 7 (12), 1602011, 2017 · 저자 원고판 · 실험 · 모델 없음) — **황화물 "compliant yet brittle" 의 원전이자 문헌 DEM 입력 (E 18.5 · H 1.9) 의 출처**.  ⛔ 재료 = **70Li₂S–30P₂S₅ 용융 급랭 유리 덩어리** (Li₆PS₅Cl argyrodite 아님 · 75 : 25 아님) · 시편 밀도 · 기공 · 진밀도 분모 **없음** · E 는 **ν 0.3 가정** · 크리프 · 탈압 없음.
> · **값 · 조건**: 광유 침지 큐브 코너 20 mN (깊이 ≈2 µm · 부하 120 s · n 39) → E 18.5 ± 0.9 GPa · H 1.9 ± 0.2 GPa (P_max/A) · G 7.1 = 계산값 · Vickers 9.8 N (기름 막 · Anstis k 0.016) → K_Ic 0.23 ± 0.04 (풀림 · n 18) · 0.34 ± 0.08 MPa·m^½ (안 풀림 · n 12) [인쇄] — Fig. 2b 표지 30 개 판독으로 n · 평균 · 표준편차 · Welch p 재현.  위 `papakyriakou2021` 줄의 "황화물 경도 0.55–1.87 GPa" 표에 넣으면 이 유리 (1.9) 가 가장 높은 쪽 · Li₆PS₅Cl 열간 펠릿 (1.87) 과 같은 높이 — **재료 칸을 같이 적어야** 한다.
> · **문헌이 옮기며 바뀐 정의 (우리 원장에 받을 때 막을 것)**: ① 경도 → "항복" — Shi 2019 DEM σ_y,SE 2 GPa · So 2021/2022 접촉 항복 임계 F_th = 2/3·H·A / min(H)·A 가 이 H 를 그대로 쓴다 (원문에 항복 세기 없음 · [우리 산술] Tabor 꼴 H/3 = 0.63 GPa ↔ MPM σ_y 0.30 (Hencky 문턱 · 일축 환산 0.32–0.45) · DEM σ_y_eff 46 MPa) ② Vickers K → "나노압입" (원문 초록부터 세 값을 한 낱말로 묶었다) ③ 70 : 30 → "75 : 25" (li2026 리뷰 표) ④ 서론의 "~20 GPa" 는 **Sakuda [8] (J. Ceram. Soc. Jpn. 2013) 인용** 이지 이 논문 측정 (18.5) 이 아니다 — du2022 · famprikis2019 의 "황화물 ≈20 GPa" 를 우리 DFT 22.06 옆에 두지 않는다.
> · **우리 계와의 거리 [우리 산술]**: E 18.5 = 우리 DEM E_eff 1.35 의 13.7 배 · MPM 1.53 의 12.1 배 (연화값은 물성 아님 · frame [2]) · 그림 4 의 LiCoO₂ ÷ 유리 E 비 9.6 ↔ 우리 DEM E_AM 140 (출처 재확인 중 · `SELF-51`) ÷ 1.35 = 104 — 우리 DEM 의 AM : SE 강성 비가 실물 꼴보다 한 자릿수 크다 (판정 아님 · LCO ≠ NCM).  ⚠ 이 논문의 취성 (K 0.23) 은 우리 DEM (SE 파괴 없음 · Auerbach K 는 활물질 값 `LHS-31`) · MPM (J2) 어디에도 없다 → SE 파괴를 넣을 때 (D6 · A10) 의 입력 출처로만.

> 2026-12-27 추가 — `koerber2024_free_standing_se_sheets_tensile_bending_compression_failure` [Koer24] (N. Körber · Y. Lu · B. Friess · K. P. Birke, *J. Energy Storage* 83, 110643 (2024) · DOI 10.1016/j.est.2024.110643 · 실험 · 계산 없음) — **"argyrodite" 라고 적힌 인장 · 압축 값이지만 우리 LPSCl 입력으로 쓸 수 있는 것이 없다.**  시료는 바인더를 넣은 100 µm 슬러리 시트인데 바인더 이름 · 양 · 입경 · 밀도 · 누른 이력이 모두 적혀 있지 않다.
> · 원문 [본문 p.8–9 · Table 5 · 6 · 면 안 두 방향 u · v · 방향마다 시료 셋 · 실온 Ar]: 인장 탄성률 257.8 · 216.6 MPa (범위 148.8–354.6 · 192.6–241.2) · 인장 강도 3.6 · 3.3 MPa · 끊어질 때 늘어남 2.8 · 3.4 % (물림 사이 30 mm 기준 · 늘림계 말 없음).  강도는 끊어지는 끝점의 값이고 (예압 0.1 MPa 포함), 저자가 글에서 파손이라 부르는 꺾인 점은 그 0.85–0.94 배다 [판독 → 카드 산술].  원판을 1.5 mm 로 쌓은 더미의 압축 계수 8.27 · 접선 계수 23.9 MPa.  원문은 기울기 구간을 적지 않았고, 그림의 점을 이으면 탄성률은 예압 뒤 변형 ≈0.56 ↔ 1.11 % (측정 간격이 다른 한 시료는 ≈0.63 ↔ 1.04 %), 압축 계수는 ≈2–8 % (하나로 정해지지 않음), 접선 계수는 ≈15–20 % 의 두 점 기울기로 되살아난다 [판독 → 카드 산술] → 탄성률에는 곡선 앞의 휨이 섞였고, 접선 계수는 멈출 때의 기울기 (≈50–77 MPa) 가 아니다.
> · ⛔ **Table 6 의 황화물 "compression strength" 16.5 MPa 는 깨진 값이 아니라 시험기 한계다** (3 kN · 저자도 p.9 에 깨지지 않았다고 적음).  LICGC (유리세라믹) 의 562.8 MPa 도 같다.  ⛔ 더미 압축 계수는 재료의 탄성률이 아니다 — 같은 논문의 산화물은 판 하나의 굽힘 탄성률이 더미 압축 계수의 10–20 배다 (LICGC 145.7 ↔ 11.97 GPa [카드 산술] · 저자는 장치 보정 곡선을 뺐다고 적음 (p.4) · 층 사이 틈과 보정하고 남은 눌림을 가르는 자료는 없음 · 황화물은 다른 시험기 (글러브박스 3 kN) 로 재어 이 배수를 황화물에 곱하지 않는다).
> · 우리 값과 견준 줄 [판정 안 함 · 재는 양이 다르다]: 시트 인장 탄성률은 우리 DFT E_VRH 22.06 GPa 의 1/86 · 1/102, `song2025_porous_argyrodite_modulus_fracture_toughness` 의 바인더 없는 펠릿 4.7 ± 1.1 GPa (360 MPa 로 누르고 60 °C 2 h · 기공 13 ± 2 %) 의 1/18 · 1/22 이다 [카드 산술].  우리 DEM E_eff 1.35 · MPM E 1.53 GPa 는 압밀에 맞춘 연화 입력이라 이 값으로 뒷받침하지 않는다.  인장 강도 3.3–3.6 MPa 는 바인더가 이어 붙인 시트의 값이라 SE 입계 강도나 우리 압밀체의 떼는 세기 (단계 6 · U3) 자리에 넣지 않는다.  누른 응력이 없어 뒤의 [Audry24MPFEM] · [Martin03] 의 강도 비와도 견줄 수 없다.
> · 쓸 것: 문헌 역학 값을 받을 때 볼 칸 다섯 = 바인더 · 밀도와 분모 · 누른 이력 · 시료 꼴 (판 하나인가 더미인가) · 기울기를 뽑은 구간 (단계 0 [제안]).  쓸 수 있는 값을 얻으려면 바인더 없는 LPSCl 300 MPa 펠릿의 밀도 (분모 1.64) · 굽힘 탄성률 · 지름 압축 강도를 재고, 강도는 떨어지는 응력 ÷ 누른 응력으로 적어 단계 6 과 견준다 [제안].  하중을 뺀 시험 · 밀도 · 속도 의존 자료 없음 · DEM 한계와 소성은 말 없음.

> 2026-11-09 추가 — **강체 + 무른 입자 혼합 압밀 3 편 (Cárdenas-Barrantes 외, LMGC Montpellier)** (`cardenasbarrantes2020_rigid_deformable_mixture_compaction_nscd` · `cardenasbarrantes2021_soft_rigid_mix_compaction_proceedings` · `cardenasbarrantes2022_soft_hard_grains_compaction_experiment_dic`) — 우리 NCM (강체) + SE (무른) 가압의 가장 가까운 공개 유비.  ⛔ **2D 원판 · 무른 입자 = 초탄성 (가역, neo-Hookean ν 0.495) · 등방 (2022 실험만 일축) · P/E 무차원 · 같은 크기 범위** → 절대값 전이 0 건.
> · **φmax 는 재료 상수가 아니라 혼합 구조의 출력** — 무른 고체 부피분율 κ 0.2 → 1 에서 Eq.(12) 적합 φmax 0.877 → 0.994 (μ 0) · 0.862 → 0.982 (μ 0.2) [PRE 2020 그림 5, PDF 벡터 경로 판독].  우리 real_14 의 SE 고체 부피분율 ≈ 0.26 (CLAUDE.md SE-DUMP 절) 은 φmax 가 κ 에 가장 가파르게 반응하는 구간 → 조성별 기공 바닥이 강하게 갈릴 것이라는 **방향** 예측.
> · 상분리 식 (15) φmax(κ) = φ0φ1,max/[φ1,max + (φ0 − φ1,max)κ] (선 입력 φ0 0.8167 · φ1,max 0.9936/0.9816 판독) 는 섞인 침대 적합값보다 **0.012–0.035 낮다** — 같은 크기에서도 섞임이 공극 채움을 돕는다.  SE ≪ AM 인 우리 계에는 그대로 쓰지 않고 보정 목표로도 쓰지 않는다.
> · **우리 Heckel = 특수형**: 본문 명시 "Secondi 식 (2) 에서 n = φmax = 1 이면 Heckel".  우리 DEM Heckel (P_y 138 MPa, R² 0.965) 은 φmax = 1 고정판 — 강체가 섞인 침대는 `P = −A ln[(φmax − φ)/(φmax − φ0)]` 로 φmax 를 남겨 적합해야 바닥이 보인다 (새 런 0).
> · **우리 f = 0 MPM 과대 압밀 (ε_sphere 1.13 % — `fam_platen_prereg_20260812.md` §11) 의 반대 극단**: 강체가 움직이며 서로 닿는 침대에서는 κ = 0.2 의 φ 가 P/E 0.4 에서도 ≈ 0.86–0.88 에 멈춘다 (판독).  본문 설명은 기하 (강체 상이 자기 jammed 충전률에 묶임); 우리 해석 = jammed 강체 골격이 압력을 받는다 (`martinbouvard2003_…` 경–경 하중 분담).  ⇒ AM 을 얼린 장애물로 두는 지금 MPM 은 이 기전을 지운다 — 재설계에서 AM 이 움직이고 AM–AM 접촉이 하중을 받는 것이 φmax(κ) 의 최소 조건.
> · **SE 영률 연화의 무차원 해석 (유비 · 산술)**: 초탄성 비압축 침대의 치밀화는 P/E 가 정한다 — 300 MPa / 24 GPa = 0.0125 (그림 3a 에서 φ 가 φ0 를 갓 벗어난 구간) vs / 1.53 GPa (MPM) = 0.196 · / 1.35 GPa (DEM) = 0.222 (φ ≳ 0.95 구간, κ = 1).  탄성 모델이 실제 E 로는 300 MPa 에서 치밀화하지 못하는 이유의 방향 해석일 뿐 — **연화 배수를 이 그림으로 정당화하지 않는다** (우리 MPM SE 는 J2 소성).
> · **2022 실험 (실리콘 0.45 MPa + PVC 1.2 GPa, ~100 원기둥, ≤ ≈ 60 kPa)**: Z − ZJ = 4.9 (φ − φJ)^0.5 (κ 무관) ↔ 2020 시뮬 ξ = 5.1 — 각자 잰 값이 만난 frame[4] 형 교차검증 사례 (같은 그룹이라 완전 독립은 아님 · φJ 선택법은 보충자료로 확인 — 아래 11-10 SM 줄).  φmax κ = 1 → 0.97 (본문) / 0.99 (SM 표 II) · κ = 0.2 → 0.88 (stated).
> · ⚠ 그림 결함: PRE 2020 **식 (4) 부호 누락** ((A4) 가 정본) · **그림 4 · 7 표식 범례 μ 뒤바뀜** (채움/빈) · 2022 그림 2a 눈금 "0.8" · 4c 음수 σ_C — 인용 시 카드의 그림별 절 · §12 확인.

> 2026-11-09 추가 — [Nezamabadi22] 해석식 (5)–(17) = 재밍 뒤 **다공 연속체 압밀식** (Kováčik 유효계수 · 맞춤 4 + Φc) — Heckel 과 나란히 쓸 공통 맞춤 틀 후보.  맞춘 p_c 를 모델끼리 비교
> (단일 속도장 MPM 의 p_c 가 재밍 기공률보다 크면 결합 골격 가설의 간접 증거).  ⚠ 2D 맞춤값 (f_E 1.2 · f_G 0.2 · α 2.5) 전이 금지.

> 2026-11-09 추가 — [Bardenhagen00/01] 의 접촉 판정은 "같은 노드를 공유" 하는 순간 = 표면이 닿기 전 셀 크기 거리에서 걸린다 (*"Resolution of the interface is commensurate with the computational grid cell size"*) → A′ 의 압밀 기공률은 **dx 수렴을 먼저 보여야** 실험 표적 (기공 10–13 % · 1.64 g/cm³ · 질량 기준) 과 비교할 수 있다 (우리 추론 — 2차 B-spline 은 지지 3 셀이라 1차보다 그 거리가 길다).

> 2026-11-10 추가 — [Hu18] (`hu2018_mls_mpm_cpic_two_way_rigid_coupling`) 의 강체 접촉 (CPIC) 도 같은 부류다 — 입자 핵이 표면 건너편 노드에 닿는 순간 (2차 B-spline 이면 표면에서 ≈ 1.5 Δx 안 · 카드 추론) 부터 임펄스가 오가고, 저자 스스로 *"only resolves features at a scale of grid Δx"* · 좁은 틈 불가라고 적는다 (§8) → 후보 A (움직이는 강체 AM) 의 압밀 기공률도 **틈 / Δx 사다리의 수렴**을 먼저 보여야 실험 표적과 견줄 수 있다.  이 논문 자체에는 압밀 · 기공 값이 없다.

> 2026-11-10 추가 — `cardenasbarrantes2022_soft_spheres_3d_compaction_nscd` (Soft Matter 18, 312–321, 2022 · 11-09 강체 + 무른 묶음의 **3D 판**) — 탄성 구 50 · 100 개 (ν 0.495 · 입자당 사면체 808 개 · 입자 간 μ 0.3 · 마찰 없는 벽 상자 · 등방) 를 NSCD + 입자별 FE (LMGC90) 로 jammed φ0 0.50 · 0.51 에서 φ ≈ 0.91–0.92 (평균 자료 끝 · 판독) · 0.96 (스냅숏) 까지 누름.  ⛔ **탄성 (가역 · 소성 없음) · P/E\* 무차원 · N ≤ 100 벽 상자 (φ0 · Z0 ≃ 3.5 는 본문이 "size effects" 라 적은 값) · 무른 구만 · 등방 · 탈압 없음** → 절대값 전이 0 건.
> · **3D 압밀 곡선 (그림 3a 판독 ±0.01)**: φ − φ0 = 0.055 (P/E\* 0.01) · 0.15 (0.05) · 0.22 (0.1) · 0.29 (0.2) · 0.33 (0.3) · 0.40–0.42 (0.7).  Heckel–Secondi `P/E* = −A ln[(φmax − φ)/(φmax − φ0)]` 맞춤 A = 0.15 (= 0.099 E, 카드 산술) · φmax 0.965 — 자료와 φ 로 −0.03 … +0.05 어긋난다 (판독 + 산술) · 저자: A 는 물리 의미가 정해지지 않았다.  미시역학 모델의 φmax 는 0.95.
> · **점접촉 Hertz DEM (YADE · 구 2500 개) 은 P/E\* ≈ 0.04 (φ − φ0 ≈ 0.14) 위에서 더 조밀한 쪽으로 벗어난다** — P/E\* 0.1 에서 φ − φ0 0.29 vs 0.22 · 0.2 에서 0.49 vs 0.29 (판독).  원문 p. 315: *"…diverges for high values of pressure due to the inability of the particles to truly deform."*  `giannis2021_stress_based_multicontact_dem` (고전 DEM 은 큰 변형에서 힘을 과소 예측) 와 **같은 부호**의 3D 증거 — 조밀 영역의 점접촉 보정은 강성을 더하는 방향.
> · **우리 DEM 이 도는 자리 (유비 · 카드 산술)**: 300 MPa ÷ E\* (E\* = E/2(1 − ν²)) = 0.023 (실제 E 22–24 GPa) ↔ **0.40** (DEM 연화 E 1.35 · ν 0.30) ↔ 0.30 (MPM E 1.53 · ν 0.49).  실제 영률의 **탄성** 구라면 300 MPa 는 점접촉이 맞는 구간이지만 충전율이 jammed 에서 +0.09 밖에 안 오르고 (⇒ 실제 치밀화는 소성 · 재배열), 연화하면 점접촉 가정이 깨진 P/E\* 구간으로 옮겨 간다.  ⚠ 우리 접촉은 Hertz 가 아니라 hooke/hysteresis · 복합 침대는 AM 이 하중을 가린다 · 이 논문은 탄성 · 등방 — **방향의 해석일 뿐** (연화 배수를 이 그림으로 정당화하지 않는다).
> · Hertz DEM 의 φ − φ0 가 P/E\* ≈ 0.2 에서 0.5 에 닿는다 (자기 φ0 ≥ 0.5 면 φ ≥ 1) = 우리 ε_sphere 음수 (겹친 부피 중복 계산) 와 같은 인공물의 공개 그림 (그 DEM 의 충전율 정의는 미기재 — 읽기는 카드 추정).
> · ⚠ **식 (8) (3D 압밀 식) 을 인쇄 그대로 쓰지 말 것**: 대괄호 `Z0 − ψ√(φ − φ0)` 는 식 (4) 와 맞추면 `+` (음수면 φ − φ0 > 0.17 에서 P < 0) · 2D 대응 문장의 `(3Γφ0)^(3/2)` 는 `3(Γφ0)^(3/2)` · 본문 상수 (Z0 3.5 · ψ 8.5 · Γ 4.4) 로 계산하면 그림 실선보다 압력이 1.6–2.3 배 낮다 (카드 산술 + 판독 · 카드 §3-4 · §12-B) → 형식 비교에만.

> 2026-11-10 추가 — `cantor2020_compaction_model_highly_deformable_particles` (Phys. Rev. Lett. 124, 208003, 2020 · 11-09 강체 + 무른 묶음의 **2D 원전** — 형제 카드 넷이 쓰는 압밀 식의 출처) — 비압축 neo-Hookean 원판 1500 개 (원판당 삼각형 92 개 · 입자 간 μ 0–0.8 · 마찰 없는 벽 상자 · 등방) 를 NSCD + 입자별 FE (LMGC90) 로 jammed φ0 0.808–0.795 에서 φ 0.985–0.973 (P/E 0.5 · 판독) 까지 누름.  ⛔ **2D · 초탄성 (가역 · 소성 없음) · P/E 무차원 · 무른 원판만 · 등방 · 탈압 없음 · 실험 대조 없음** → 절대값 전이 0 건.
> · **압밀 식 (원전)** `P/E = −(bφ/2π){Z0 + k(φ − φ0)^α} ln[(φmax − φ)/(φmax − φ0)]` = 입상 응력 텐서 P = (φZ/π)σℓ + 배위수 법칙 (α ≃ 0.5 · k ≃ 5.1 · 마찰 무관) + **네 강체 벽 사이 입자 하나**의 로그 법칙 (b ≃ 0.12) 을 P ≡ (Zφ/2π)Pp 로 척도화한 것.  맞춘 값: 압밀 곡선에 φmax (본문 0.998 μ 0 · 0.968 μ 0.8 — *"Simple fitting of Eq. (6)"*) + 같은 계산의 보조 자료에 b (단일 입자) · k (Z–φ).  초록의 *"free from ad hoc parameters"* 는 그렇게 세어 읽는다.
> · **접촉 변형 닫음은 오차의 부호가 바뀌며 틀린다 (그림 4 · 판독 + 카드 산술)**: Hertz–Mindlin / 유효 매질류와 같은 부류의 K1 (식 2) ÷ 측정 K = 1.8 (jammed) → 0.9 (φ 0.86) → 0.23 (φ 0.966) → 0.06 (φ 0.986).  원문 p. 3: *"defining local strains only by means of the contact deflections … should be reconsidered"*.  ⇒ 영률을 한 배수로 고쳐서는 양 끝을 함께 못 맞춘다 — 우리 DEM 의 연화 영률 (300 MPa 한 점에 맞춘 것) 이 다른 압력 · 탈압으로 옮겨 가지 않는다는 방향 해석 (2D · 초탄성 · 해석 닫음 한정 · DEM 을 직접 겹친 대조는 3D 판).
> · **우리 Heckel 과의 관계**: 식 (6) = Heckel–Secondi 의 상수 A 를 A(φ) = bEφZ(φ)/2π (jammed 0.06E → 가장 조밀한 곳 0.12E · b 0.12 · 카드 산술) 로 바꾼 것.  저자의 Heckel 평 (p. 1): 상수 둘 (K · B) 이 *"not clearly related to physical or mechanical properties"* — 우리 P_y 138 MPa 를 물성으로 인용하지 않는 근거 +1.  같은 그림에서 Heckel 선은 마찰 0 자료와 −0.010 (P/E 0.01–0.025) … +0.019 (0.25) 어긋난다 (판독).
> · ⚠ **본문 상수를 그대로 쓰지 말 것 (판독 + 카드 산술)**: b 는 본문 · 범례 0.12 ↔ 그림 4 · 5 의 선 0.15 (형제 PRE 2020 본문 0.14) · φmax (μ 0.8) 는 본문 0.968 ↔ 같은 논문 자료점 0.973 ↔ 그림의 선 0.978–0.981 · Z0 · φ0 는 본문에 숫자가 없다 (그림 역산 Z0 ≈ 3.9 · φ0 ≈ 0.81 · μ 0).  단일 입자 자료가 요구하는 b 는 압력에 따라 0.11–0.22 — b 는 물성이 아니라 맞춤 양이다.

> 2026-11-10 추가 — `cardenasbarrantes2021_soft_pentagons_compaction_micromechanics_nscd` (Phys. Rev. E 103, 062902, 2021 · 11-09 강체 + 무른 묶음의 **입자 모양판** — 무른 오각형을 같은 조건의 원판과 나란히) — 비압축 neo-Hookean (ν 0.495) 정오각형 500 개 · 원판 500 개 (입자당 삼각형 92 개 · 입자 간 μ 0 · 0.1 · 0.2 · 0.4 · 0.8 · 마찰 없는 벽 상자 · 등방 · 일정 속도) 를 NSCD + 입자별 FE (LMGC90) 로 jammed (강체 입자로 만든 상태 · φ0 0.817–0.826 오각형 · 0.808 원판) 에서 φ 0.987–0.998 (오각형) · 0.960–0.970 (원판) 까지 누름 (벡터 표식 판독 ±0.0005).  ⛔ **2D · 초탄성 (가역 · 소성 없음) · P/E 무차원 · 무른 입자만 · 등방 · 탈압 없음 · 실험 대조 없음** → 절대값 전이 0 건.
> · **모양의 효과는 마찰이 작을 때만 보인다 (판독)**: 같은 P/E 에서 오각형 − 원판 = +0.011–0.015 (마찰 0) ↔ ±0.003 (μ 0.8).  마찰이 내리는 충전율 (μ 0 − μ 0.8 · 같은 P/E) = 0.014–0.031 (오각형) · 0.005–0.017 (원판) — 원판은 μ 0.4 와 0.8 이 0.0002 안에서 겹친다.  ⇒ 우리 DEM · MPM 이 SE 를 구로 두는 것의 오차는 입자 간 유효 마찰이 클수록 작다는 방향 (2D · 탄성 한정 · 카드 추론).
> · **작은 변형 (접촉 변형) 닫음이 어긋나는 범위 (그림 2 · 판독 + 카드 산술)**: 식 (10) (결합 변형 = 거시 변형의 1/4 · Z0 ≃ 4) 은 마찰 0 오각형에서 φ ≤ 0.90 (φ − φ0 ≤ 0.07) 까지 0.7–1.3 배 안이고, 그 뒤 같은 φ 의 압력을 2.0 배 (φ 0.95) · 3.2 배 (0.98) · 5.9 배 (0.997) 과소 예측한다; μ 0.8 은 처음부터 1.4 배 → 6.6 배 (0.98); 식 (10) 은 P/E ≈ 0.08 에서 φ = 1 을 넘는다 (포화 없음).  원문 p. 8: *"an increasing mismatch as the solid fraction increases"*.  PRL 판의 K1 줄 (강성으로 본 같은 실패) 과 같은 부호 — 새 정보는 **마찰이 있으면 그 닫음이 처음부터 어긋난다**는 것 (식에 마찰이 들어갈 자리가 φ0 뿐).
> · **압밀 식 (11) 의 닫음이 바뀌었다**: PRL 판의 단일 입자 상수 b 대신 계수를 작은 변형 극한에 묶는다 — (φmax − φ0)/(4φ0·모양 인자), 모양은 넓이 인자 (n_s/2) sin(2π/n_s) (오각형 2.378 · 원 π) 하나.  저자: 미지 매개변수 = φmax 하나.  ⚠ **인쇄 그대로 쓰지 말 것 (판독 맞춤)**: 중괄호 `Z0 − ξ(…)` 는 `+` (그림의 선은 `+` 일 때 rms 0.0004 · `−` 는 0.008 넘게 어긋남) · φmax 는 본문에 숫자가 없다 (선: 오각형 0.9995 / 0.985 · 원판 0.980 / 0.968) · 본문 Z0 ≃ 4 ↔ 선 3.1 (μ 0) / 3.6–3.7 (μ 0.8) · 그림 3 의 μ 0.8 선은 φmax 0.980 (그림 2 는 0.985).  선 ÷ 자료 (같은 φ 의 압력) = 1.1–1.4 (마찰 0 오각형) · 0.85–0.95 (μ 0.8) — 상수 하나를 줄인 대가로 포화 위치와 강성이 φmax 한 값에 묶였다.
> · **같은 그룹 · 같은 코드의 무른 원판 곡선이 판마다 다르다 (두 카드 판독)**: PRL (1500 개 · 응력 단계) ↔ 이 논문의 원판 (500 개 · 일정 속도) 이 같은 P/E 에서 φ 로 최대 0.019 (μ 0) · 0.021 (μ 0.8 — 대부분 jammed φ0 0.795 ↔ 0.809 의 차) · φmax (μ 0) 본문 0.998 ↔ 선 0.980.  ⇒ 2D 소형 계산은 **꼴 · 순서의 대조**에만 쓰고 0.01 수준의 값 차를 모델 차로 읽지 않는다 (시료 수 · 오차막대 없음).

> 2026-11-10 추가 — [Homel17] (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`) 가 위 [Bardenhagen00/01] · [Hu18] 두 줄의 **저자 진술판**이다 — MPM 접촉면은 셀 한 칸 안에서만 해상되어 다가오는 두 물체 사이에 비물리적 틈이 남고, *"for compaction of granular materials (or porous materials with a high internal surface area), this could lead to a value of the continuum density that is inconsistent with the particle density.  This error decreases with mesh refinement but should be accounted for when interpreting mesoscale results"* (§4.2 · Fig. 6 의 두 표면 띠 사이 흰 틈 ≈ 1 셀, 판독).  ⇒ 접촉을 넣은 MPM (후보 A′ · 표면 표지 분할) 의 압밀 기공률은 **dx 사다리로 틈의 몫을 먼저 빼야** 실험 표적과 견줄 수 있다 (지름 7 셀 SE 에서 틈 1 셀 = 지름의 ≈ 14 % 규모, 카드 산술 · 처음부터 이어 뿌린 면에는 틈이 없고 미끄러져 새로 만나는 면에 생긴다, 카드 추론).  ⚠ 이 논문에 압밀 곡선 · 기공 값은 없다 (동적 하중 · 초탄성 + 인장 손상 · 2D 평면변형).

> 2026-11-10 추가 — `cardenasbarrantes2022_soft_hard_grains_compaction_experiment_dic` **보충자료 (SM) 반영** (11-09 묶음의 2D 실험 · 카드의 [미확인] 22 자리 중 13 자리 해소).  ⛔ 2D · 실리콘 / PVC · kPa · 초탄성 · 평면 응력 → 절대값 전이 0 건 그대로.
> · **jamming 판정 절차 (SM p. 1)**: 세 시료 평균 P–ε 에서 압력이 0 근처에 머물다 오르기 시작하는 변형 ε_J → 그 ε 의 φ · Z = φJ · ZJ.  값 (SM 표 I · κ 0.2 · 0.5 · 0.8 · 1.0): φJ 0.834 · 0.831 · 0.810 · 0.780 · ZJ 3.31 · 3.50 · 3.25 · 3.30.  수치 문턱은 없다 (그림의 P0 선 ≈ 0.92 kPa = 끝 압력의 1.9 % · 카드 벡터 판독).  → 우리 재설계의 "느슨한 출발 · φJ 를 출력으로" 는 **판정 규칙과 문턱을 결과 전에** 적어야 후보 사이 비교가 된다 (단계 0).
> · **식 (1) 을 닫는 입력 (SM 표 II)**: φmax 0.88 · 0.94 · 0.98 · 0.99 · E\* 2.67 · 1.00 · 0.62 · 0.50 MPa · Γ (전역 ÷ 국소 변형비) 5 · 4 · 3.4 · 3.05.  이 값으로 계산한 식 (1) 은 그림의 실선과 모양이 같고 압력이 3–18 % 높다 · κ 0.5 평균 자료와는 끝에서 ±6 %, 중간 밀도에서 최대 ≈ 1.7–1.9 배 높다 [카드 산술 + 판독] · 자료는 φJ → φmax 의 40–68 % 까지만 간다 (φmax = 맞춘 점근값 · 정한 방법은 SM 에도 없음).  ⚠ 본문 ↔ SM: φmax(κ = 1) 0.97 ↔ 0.99 · E\* 는 본문 정의에 E0 0.45 MPa 를 넣은 값의 1.65–1.78 배.  ⇒ 닫힌 꼴 압밀 식은 후보 출력의 **요약 · 비교 틀** 로만 (보정 표적 아님 — 3D 판 줄과 같은 결론).
> · **Γ 는 강체가 많을수록 크다** (3.05 → 5): 같은 판 변형에서 접촉 변형의 몫이 줄고 재배열이 더 맡는다.  우리 DEM 압축 궤적의 ⟨δ/d⟩ 대 판 변형으로 새 런 없이 잴 수 있는 관측량 (D0) — 값 (2D · 탄성 · 평면 응력) 은 기대값으로 쓰지 않는다.
> · **접촉 길이 선형의 "Hertz 척도 유도" (SM 식 5–11) 는 근거로 쓰지 않는다**: SM 식 (8) 이 ZJ 를 뺀 꼴이라 본문의 배위수 법칙과 함께 쓰면 선형이 아니라 √ 꼴이 나오고 [카드 산술], 같은 그룹의 2021 학회판 (EPJ Web Conf. 249, 05004 · inbox 원문) 은 그 선형이 2D Hertz 법칙과 "맞지 않는다" 고 적었다.  ⟨l⟩ ∝ φ − φJ · 조성 무관은 **실측 사실** 로만 (피복 정의의 모양 기준).
> · **k 4.9 ↔ ξ 5.1 을 "±4 % 일치" 로 쓰지 않는다**: 그림 2a 의 파선은 4.5 로 읽히고 κ 0.5 평균 자료 단독은 ≈ 3.6 [판독 · 카드 산술] — 흩어짐 ±25 % 안의 같은 자릿수.  실험은 평면 응력이라 입자 면적 합이 줄고 (κ 0.5 에서 −8 % · 카드 산술) 2020 시뮬은 평면 변형률 — 같은 "2D φ" 가 아니다.

> 2026-11-10 추가 — `vu2019_soft_grain_compression_beyond_jamming_dic` (Phys. Rev. E 100, 042907, 2019 · 위 2022 혼합 실험과 **같은 장치의 선행판** — 무른 입자만 · **초탄성 실리콘** (E 0.45 MPa · ν 0.495) 과 **탄소성 한천 1 %** (E 10 kPa · ν 0.15 · Ep 1.8 kPa · σy 500 Pa) 을 따로 · 약 100 개 원기둥 (20 / 30 mm) · 일축 0.5 mm 단계 + 1 분 이완 · 초탄성 ∼20 % · 소성 ∼40 % 전역 변형).  ⛔ 2D (바닥면 · 위 자유) · 모델 재료 · kPa 이하 · 하중 쪽만 · 수치 대조 없음 → 절대값 전이 0 건.
> · **소성 입자의 재밍 뒤 압밀 — 무엇이 언제 바뀌나 (꼴만)**: 특정 접촉 길이 L (접촉 길이 ÷ 둘레) 이 공칭 φ0p ≈ 0.99 까지 선형 뒤 준선형 · φ > 1.15 에서 접촉 길이 분포가 겹친다 (*"the contact network of the packing is frozen"* · 그 뒤 치밀화 = 재료 압축 · p. 6–7) · 평균 모양은 압축 축 방향으로만 납작 · 입자 안은 전단 띠 없이 고르게 흐른다 (p. 12).  ⚠ 한천은 **압축성** (ν 0.15) — 깊은 끝 (공칭 φ 1.34 · 바닥면 넓이 −25 % [카드 산술]) 은 비압축 SE (K ≈ 26 GPa · 300 MPa 에서 부피 ≈ 1 %) 에 없는 체제라 SE 기공 바닥 근거로 쓰지 않는다.
> · **공칭 φ ↔ 실제 넓이 분율**: φ = 처음 모양 넓이 합 ÷ 상자 (p. 4 · 압축성이면 > 1) — I2 = det C 평균으로 보면 소성 1.34 → 실제 ≤ 0.99 · 두 번째 교차 0.99 → ≈ 0.91 (그때 벽 응력 ≈ 0.92 σy) · 초탄성 (ν 0.495) 도 바닥면 넓이 −2 % (위 자유) [판독 + 카드 산술].  우리 DEM ε_sphere 음수 (겹침 중복) 와 같은 '정의 때문에 물리 범위를 넘는 값' 이지만 원인이 다르다 — 보고에 공칭 · 실제 · 질량 기준을 나란히.  같은 장치 2022 판의 φ 는 경계 기준이라 정의부터 다르다 (그 SM 그림 1 의 φ(ε) 가 공칭 정의의 0.99 대신 0.905 · 카드 산술).
> · **재밍점 정의 = 법칙 계수**: 같은 그림 2c 판독에서 Z − ZJ = k(φ − φJ)^0.5 의 k 가 φc 0.737 (Z ≈ 4) 기준 ≈ 2.0 ↔ 압력 상승 쪽 재밍점 (φ 0.70–0.71 · ZJ 3.0–3.3) ≈ 4.0–4.8 [카드 산술] — 위 2022 줄의 "k 4.9 ↔ ξ 5.1" 은 재밍점 정의를 함께 적어야 뜻이 있다.
> · ⚠ 이 논문의 그림 3a · 3b 맞춤선 기울기 (그려진 2.24 · 1.69 [판독]) ↔ 인쇄 2.63 · 1.23 · 그림 2a 응력 축 'MPa' (kPa 의 오기로 보임 · 정의는 '힘 ÷ 계 너비') — 인쇄 값을 기대값으로 쓰지 않는다 (카드 §3-3b · §12-B).

> 2026-11-10 추가 — `bares2021_soft_rigid_mix_experiment_dic_proceedings` (EPJ Web Conf. 249, 05004, 2021 · Powders & Grains 학회 발표문 4 쪽 · 위 2022 혼합 실험과 **같은 장치 · 같은 재료의 앞 판** — 실리콘 0.45 MPa + PVC 1.2 GPa 원기둥 **96 개** (무른 1/2 · 작은 2/3) · κ 0.5 **한 실험** (φ 0.795 → 0.915) + κ 0.2 / 0.5 / 0.8 표준편차 곡선 · 마찰 실측 0.05 ± 0.02).  ⛔ 2D (바닥면 · 위 자유) · 초탄성 + 강체 · 응력 축 'MPa' (같은 장치 2022 평균 (kPa) 과 같은 φ 에서 1.1–1.8 배라 kPa 로 읽힘) · 하중 쪽만 · 맞춤 · 수치 대조 없음 → 절대값 전이 0 건.
> · **2022 판과 같은 자료가 아니다**: 같은 φ 에서 응력 1.1–1.8 배 · Z 0.14–0.32 낮음 · φj 0.84 ↔ 0.831 (한 실험 ↔ 세 시료 평균) [판독 + 카드 산술] · 2022 Letter 는 이 글을 장치 · 기름 · PVC 변형 무시의 근거로만 인용한다 (*"setup partially introduced by [12,33]"*) — 이 글의 실험이 2022 의 세 시료 가운데 하나인지는 [미확인].
> · **하중 없는 근접의 기준선**: σ ≈ 0 · Z 2.48 인 출발에서 특정 접촉 길이 0.13 [판독] — 닿은 원의 0.5 mm 근접 호만으로 Z 2.5 면 ≈ 16 % (13–25 %) [카드 산술 · 가정: vu2019 의 문턱] · 같은 장치 vu2019 는 재밍 전 0.09 · 2022 는 재밍에서 ≈ 0–2 % → 기준선은 판정 규칙이 정한다.  우리 MPM 피복 (근접 띠만 · `MPMC-02`) 도 하중 0 프레임의 기준선을 먼저 잰다.
> · **"하중이 균형인 듯" (p. 4) 은 측정이 아니다**: 단단한 입자 변형 (σ/E_PVC ≈ 6 × 10⁻⁵ · 카드 산술) 은 영상 잡음 (≈ 10⁻²) 아래 · 근거는 무른 입자 평균 변형이 전역 응력을 따른다는 것 하나 (그것도 φ ≥ 0.90 에서만 · (1 − 𝒞)/σ 가 0.84 → 0.90 에서 2.4 배 변함 · 카드 산술) · 2D · 단단한 입자 개수 · 넓이 절반.  AM 이 부피 다수인 우리 전극 (DEM 실측 AM–AM 몫 0.52–0.68 · AM 차폐) 의 하중 분담 ② 근거로 쓰지 않는다.
> · ⚠ 원문 어긋남 (카드 §12-B): "φj 0.84 · Z slightly above 3" ↔ 그려진 Z 3.6 · 비구형도 정의 문장의 비가 거꾸로 · 평균 𝒞 0.966 ↔ 분포의 1 차 모멘트 ≈ 1.03 · 삽도 std ≤ 1.8 × 10⁻⁴ ↔ 분포 폭 0.003–0.09 · 접촉 길이 선형 = "2D Hertz 와 맞지 않음" (이 글) ↔ "Hertz 척도로 예측" (2022 SM).

> 2026-11-11 추가 — `bardenhagen2005_mpm_foam_densification_simulation` (J. Mech. Phys. Solids 53, 597–617, 2005 · **기공을 계산에서 뽑는 연산자와 그 기준선** — 발포체 단위 셀 (상대밀도 7.9 · 9.6 %) 을 입자 기법 (GIMP) 으로 공칭 변형률 90 % 까지 누르며 기공을 추적).  ⛔ 탄성 발포체 뼈대 (K 10.2 · G 7.2 GPa) · 분말 아님 · 끝 반력 3.9–6.7 GPa · 소성 · 탈압 없음 → 절대값 전이 0 건 (남는 기공 35–38 % 포함).
> · **연산자 한 쌍 (식 1 · 2 · p.610)**: p = (V_bulk − V_microstructure)/V_bulk (V_bulk = 피스톤 아래 부피 · V_microstructure = 물질점으로 추적한 뼈대 부피 — 계산식은 미인쇄) ↔ 비압축 기준선 p_inc = 1 − φ/(1 − ε_eng).  둘을 나누면 (1 − p)/(1 − p_inc) = J (고체의 평균 부피비) → **p − p_inc = (고체 분율) × (1 − J)** [카드 산술].  우리 MPM 의 `1 − solid_vol/(area·height)` 은 고체 부피를 씨앗 때 값으로 고정한 **식 (2) 꼴**이다 [우리 코드 판독 · `scripts/mpm3d_compaction.py` 2794 · 3261 행] — 누른 채의 추적 기공과는 순수 SE 에서 ≈ 1.1 %p · 복합 (SE 가 부피의 ≈ 0.25) 에서 ≈ 0.3 %p 다르다 (SE 평균 압력 300 MPa · K 25.5 GPa 가정 · 카드 산술) → 기공 열마다 '고체 부피 고정 / 추적' 과 '누른 채 / 뺀 뒤' 를 표기.
> · **조밀 끝의 민감도**: dp/dJ = −(고체 분율) — 그 논문 ε 0.9 에서 −0.78 · −0.97, 우리 침대에서 ≈ −0.85 ~ −0.9 → 고체 부피 1 % 의 정의 차 = 기공 0.9 %p (우리 ε_sphere ↔ 합집합 1.251 %p 와 같은 부류).
> · **연산자를 적지 않으면 생기는 일**: 그 논문 Fig. 8 의 lattice 곡선은 ε 0.18–0.81 에서 비압축선 아래 (J 최대 1.11) — 압축 하중의 평형 계에서 고체 부피가 11 % 늘려면 평균 1.2 GPa 의 순 인장이 필요하다 (실제는 압축 수십 MPa) → 부피 측도의 오차로 읽힌다 (카드 산술 · 저자 설명은 압축 · 인장 구역의 경쟁).  ⇒ 점검 문장: 추적한 고체 부피 변화는 거시 평균 압력 ÷ (K × 고체 분율) 과 같은 부호 · 같은 자릿수여야 한다.
> · **'완전 치밀화' 는 비압축 가정의 운동학적 이름** (ε = 1 − φ) — 그 지점의 실제 기공 0.345 · 0.384 (카드 판독) · 고체는 부피로 16 · 37 % 눌려 있다.  밑에서 본 구멍 넓이 (lattice 12.5 % > random 5.1 %) 와 부피 기공 (0.345 < 0.384) 은 순서가 반대 (카드 판독) → 단면 · 투영 기공과 질량 기준 기공을 한 순위에 섞지 않는다.

> 2026-11-12 추가 — `doux2020_pressure_effects_sulfide_se_jmca` (Doux 외, J. Mater. Chem. A 8, 5049–5055, 2020 · 실험 · 모델 없음 — ⚠ 같은 1저자 · 같은 해의 **다른 논문** `doux2020_stack_pressure_assb` (AEM) 와 구분) — 같은 재료 (Li₆PS₅Cl · NEI 상용) 의 **순수 펠릿 성형압 4 점 상대밀도 + σ** 와 **적층압 · 전극 접촉 σ 이력**.  ⛔ 밀도는 **성형압을 뺀 뒤** ("physical measurements") · **진밀도 분모 미인쇄** (1.64 · 1.860 둘 다 원문에 없음) · 70 mg · ⌀10 mm · 3 분 · 입경 미상 · 300 MPa 점 없음.
> · **펠릿 밀도**: 50 / 150 / 250 / 370 MPa → 상대밀도 68.3 / 70.3 [판독] / 75.4 / ≈77 % (기공 31.7 / 29.7 / 24.6 / ≈23 % · 자기 분모) · σ 0.99 / 1.43 [판독] / 2.06 / 2.28 mS/cm (적층압 25 MPa).  분모를 거꾸로 풀면 (m 70 mg · ⌀10 mm · σ · Fig 3b 저항 판독) 1.77–1.98 g/cm³ [카드 산술 · 가정 넷] — 분모가 1.860 이었다면 겉보기 1.40 / 1.44 g/cm³ (250 / 370 MPa) → 랩 표준 1.64 기준 기공 14.5 / 12.4 % · 1.64 였다면 24.6 / ≈23 % — **분모 하나로 ≈10 %p** (위 10-14 묶음 · `tron2023` 의 ≈11 %p 와 같은 크기).  ⇒ 결과 전 대조 항목으로 쓸 때 분모 · 상태 표지 필수 · 맞춤 표적 아님.
> · **뺀 뒤 Heckel** (4 점 · 자기 분모): P_y ≈ 0.90 GPa (R² 0.95) [카드 산술] — 가압 중 Heckel (`lee2025` 294–344 MPa · 우리 DEM 138 MPa) 과 같은 양이 아니다 (뺀 뒤 자료는 탄성 회복이 섞여 평평하다).
> · **측정 규약 (σ · B 축)**: 같은 370 MPa 펠릿이 적층압 2 → 70 MPa 에서 Ti 0.22 → 2.33 · 탄소 1.72 → 3.02 mS/cm [판독] — 탄소 ÷ Ti = ×7.8 (2 MPa) · ×1.8 (25) · ×1.3 (70) · 감압 가지가 같은 압력에서 높다 (Ti ≤ 2.47 배 · 탄소 ≤ 1.22 배).  우리 망 · 복셀 σ (판 면 전체 Dirichlet) 는 **탄소 전극 측정과 짝** — 실험 σ 앵커는 전극 · 적층압 · 감압 이력과 함께 적는다.
> · **기공 ↔ σ**: MWBH 를 370 MPa 점에 맞추면 σ₀ 3.36 mS/cm · 측정 ÷ MWBH 0.93 / 0.72 / 0.52 (250 / 150 / 50 MPa) [카드 산술 · 자기 분모] · 고주파 입계 호는 50 MPa 에만 (전체 저항의 ≥ 8 % [판독]) — `miss2026` 의 "ε > 0.17–0.2 = 계면 지배" 와 같은 방향.
> · ⚠ 압력을 뺄 때의 **치수 회복 · 가압 중 두께는 없다** (언로딩 트랙의 대조점 아님) · 적층압 σ 이력은 전극–SE 계면 접촉이 하중을 빼도 남는 것으로 읽힌다 [카드 추론 — 저자는 "contact … depends strongly on the stack pressure" 까지].

> 2026-11-12 추가 — `kodama2020_high_pressure_insitu_xct_sulfide_se_voxel_simulation` (Kodama 외, J. Power Sources 462, 228160, 2020 · 실험 + 영상 기반 전도 계산 · 압밀 역학 계산 없음) — 순수 황화물 (주 **Li₆PS₅Br · 75–150 µm 체 분급**) 을 **누른 채** (스프링 하중 셀 · PEEK · 0 → 103.8 → 28 MPa) X 선 CT (복셀 1.62 µm · 시야 1.14 mm) + EIS (25 °C).  ⛔ **기공률 · 상대밀도 · 진밀도 숫자가 원문에 없다** · 재료 Br (LPSCl 은 σ 그림 하나) · 입경 우리 SE 의 75–150 배 · 최대 103 MPa (300 MPa 점 없음).
> · **압밀 곡선 (변형률 = 집전체 거리 · CT)**: 0.26 (14.5) · 0.38 (27) · 0.43 (46) · 0.47–0.49 (74–100 MPa) [판독] — 103 MPa 변형의 ≈81 % 가 27 MPa 까지 · 할선 55 → 211 MPa · 34 → 100 MPa 접선 ≈0.7 GPa [카드 산술].  다이면 D = D₀/(1 − ε) 이고 D ≤ 1 → **처음 충전 D₀ ≤ 0.51–0.53** [카드 산술 · 상한] — D₀ 가 없어 D(P) · Heckel 은 못 만든다.
> · **누른 채 기공 (2D 판독만)**: 계산 단면 흰 면적 ≈31 % (8.4 MPa) → ≈1.2 % (103.0 MPa · 경계 화소 포함 ≤ 4.3 %) · 인쇄 CT 단면 27–40 % → 4–18 % (문턱 64–128 에 따라) [판독 · 단면 한 장] — 복셀 1.62 µm 미만 틈이 빠지므로 **하한**.  랩 표준 (LPSCl · 300 MPa · 1.64 · 10–13 %) 과 견주지 않는다 — 재료 · 입경 · 압력 · 측정 넷 다 다르다.
> · **기전 (정성 · Fig 3b)**: 8.4 → 31.4 MPa 입자 **파쇄** · 작은 조각이 틈을 메움 → 103 MPa 경계가 안 보임 (상온 가압 소결) — 큰 SE 의 치밀화는 파쇄가 먼저 (우리 SE ≈1 µm 체제와 다를 수 있다 · 단계 4 의 경고).
> · **감압 (Fig 4)**: 103.8 → 28.2 MPa σ −19.7 % · 같은 압력 가압 σ 의 1.65 배 (치밀화 비가역) · 변형률 0.462 → 0.473 (오차 ±0.02 안 — 되돌아옴 측정 불가 · 저자의 '25 GPa 로 일정' 은 자료로 가를 수 없고 다이 기울기는 E 가 아니라 구속 탄성률 M) [판독 · 카드 산술] — 언로딩 트랙의 정량 대조점 아님.

> 2026-11-12 추가 — `jeong2024_operando_densification_chemomechanics_se_size_composite_cathode` (Jeong 외, Adv. Energy Mater. 14 (23), 2304544, 2024 · 실험 + 선형 탄성 메조 모델 · DEM 없음) — **같은 계 (NCM811 + NEI Li₆PS₅Cl · 70 : 27.5 : 2.5 wt%) 에서 SE 입경만 바꾼 복합 양극**의 무하중 기공 · 재압축 순응.  ⛔ 기공 = **XCT 분할 · 압력 뺀 뒤 ("without pressure") · 복셀 0.92 µm** (1 µm SE = 복셀 1 개) · 진밀도 분모 없음 · XCT 시편 성형압 미인쇄 → 절대값 전이 0 건.
> · **입경 → 기공 (방향)**: SE ≈1 µm **11 %** ↔ 3–5 µm **16 %** (p.3 · p.7) — 같은 논문에 L **18 %** (결론) · p.4 는 두 값을 뒤바꿔 적음 · 모델 대표 부피 9.26 / 15.88 % · Fig. 2b 두께 방향 10 점 평균 0.109 / 0.163 [판독].  우리 DEM 의 입경 뒤집힘 (AM 62 wt% 에선 큰 SE → 기공 ↓ · 82 wt% 에선 ↑ — D0.5 16.1 → D1.5 20.1 %, CLAUDE.md 표기) 구간 안 (70 wt%) 의 실측 점이고 **AM 많은 쪽과 방향이 같다** — 결과 전 대조 항목은 **방향만** (상태 · 연산자 · 조성 다름).
> · **'임계압 ≈400 MPa' 는 Heckel P_y 가 아니다**: 370 MPa 3 분 선가압 펠릿을 꺼내지 않고 5→500 MPa (1 µm s⁻¹) 재압축한 두 곡선이 만나는 점 (Fig. 2c · S 곡선은 끝점을 L 에 맞춰 옮김) · 그 위 "상대밀도 ~100 %" 는 *"It is likely …"* 가설 (기공 측정 없음) · [판독] 5→400 MPa 변위 L ≈103 / S ≈34 µm · S 는 ≤ 370 MPa 에서 가파르고 (≈41–61 MPa µm⁻¹) **370–400 MPa 에서 물러짐** (≈17 → ≈10) → 꺾임이 **선가압압 바로 위** = 선행 압밀 이력의 흔적일 수 있다 [카드 해석 · 원문은 가르지 않음].  우리 순수 SE DEM P_y 138 MPa · MPM σ_y 0.30 GPa 옆에 놓지 않는다 (정의 다름).
> · **우리가 할 수 있는 검사** (단계 6 · R3 · R4): 우리 침대를 370 MPa → 내림 → 500 MPa 재압축으로 돌려 재압축 곡선의 꺾임이 선가압압에서 나는지 — 나면 문헌 "임계압" 은 이력 표지로 읽는다.  ⚠ 시편 높이 · 밀도 · 내리는 곡선이 원문에 없어 변형률 · 기공 대조는 불가 (h ≈1 mm 를 원문 변형률 속도에서 역산하면 축 변형률 L ≈12 % · S ≈5 % [카드 산술 · 가정]).
> · ⚠ 원문 이론 부피비 0.58 : 0.42 (무게비 70 : 27.5 에서) 는 정본 카드의 NCM811 진밀도 4.74–4.80 · LPSCl 1.64 (랩 표준) / 1.87 로 재현되지 않는다 (필요 ρ_SE/ρ_NCM = 0.54 → ρ_SE ≈2.6 g cm⁻³ [카드 산술]) — 분할비가 "이론과 맞다" 는 검증 문장은 확인 불가.  모델 물성 E_SE 22 GPa · ν 0.27 (K 15.9 GPa [카드 산술]) · E_AM 200 GPa · k₀ 0.4 mS cm⁻¹ 은 Naik 2023 인용 · 선형 탄성 · 압밀 · 소성 · 탈압 없음.

> 2026-11-17 추가 — `ohashi2021_am_youngs_modulus_ion_transport_voxel_fem_ct` [Ohashi21] (A. Ohashi · M. Kodama · N. Horikawa · S. Hirai, J. Power Sources 483 (2021) 229212 · 실험 + 선형 탄성 복셀 FEM · 압밀 계산 없음) — ⛔ **기공 숫자 없음** (Li₅.₅PS₄.₅Br₁.₅ · 누른 채 · 0 → ≈400 MPa · CT 는 활물질 대리 분율만 · 진밀도 없음) — 이 절에 주는 것은 압밀 끝의 **σ 표지 '포화 압력'** 하나: 순수 SE ≈300 · 지르코니아 (200 GPa · 단단한 활물질 대리) 22 % ≈350 · 39 / 52 % > 400 · 나일론 (2 GPa · 무른 대리) 29 / 61 / 75 % ≈250 MPa [인쇄 · 그림 6 · *"approximated values"* · 정의 두 문장].
> · 읽는 법: 단단한 상 분율 ↑ → SE 가 덜 눌려 (결합 탄성 계산의 SE 평균 응력 = 인가압의 0.73 → 0.49) 포화가 늦어진다는 방향 — 기공 floor 의 E 의존과 같은 쪽의 다른 양 [카드 추론] · ⚠ 두 대리는 모양 (구 ↔ 불규칙) · 고분자 소성도 달라 영률만의 효과가 아니다 · 랩 표준 (1.64 · 10–13 %) 옆에 놓을 값 없음.

> 2026-11-12 추가 — `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` (Korjus 외, Energy Storage Mater. 82, 104589, 2025 · 실험 · 계산 없음) — 순수 **Li₆PS₅Cl (NEI · 응집체 · 결정 ≈50 nm)** 을 **누른 채** (일축 다이 ⌀7.0 mm [카드 산술] · 76.2 → 127 → 255 → 382 → 510 MPa · 단계 30 분 · 76.2 MPa 로 감압 · RT) ESRF μ-CT (0.6 µm · 분해능 ≈1.8 µm) + EIS.
> · **두께 · σ (Fig 2a)**: 480.0 · 450.0 · 381.0 · 345.2 · 331.2 µm · σ 0.658 · 0.992 · 1.336 · 1.493 · 1.619 mS/cm [판독] — ≈250 MPa 이후 평탄 · 76 → 255 MPa 가 두께 감소의 67 % [카드 산술].
> · ⛔ **기공 (Fig S11) 은 재현 안 되는 환산값**: 원문 12.12 · 11.58 · 10.21 · 9.50 · 8.61 % [판독] = ex situ 나노 CT 9.5 vol % (382 MPa · 뺀 뒤 · 다른 펠릿) 앵커 + 두께 '선형' 환산 — 같은 두께 · 저자 가정 (질량 · 결정밀도 · 면적 일정) 이면 34.9 · 30.6 · 18.0 · 9.5 · 5.7 % [카드 산술] · 앵커와 무관하게 ε(76.2 MPa) ≥ 31 %.  300 MPa: S11 보간 10.0 % ↔ 재계산 15.2 % (앵커 5–15 % 면 11.0–20.3 %) — 랩 표준 (LPSCl · 300 MPa · 1.64 · 10–13 %) 옆에 둘 때 '재현 안 됨 · 진밀도 분모 없음' 표지 · 판정하지 않는다.
> · **어느 공극까지 세나 (단계 0)**: 같은 펠릿 기공 부피의 90 % 가 < 1 µm (중앙 지름 479 nm · 나노 CT) · μ-CT 이진 '기공' 등급은 해상도 아래 작은 입자까지 삼켜 76.2 MPa 단면의 ≈54 % (문턱 따라 48–61 %) [판독 · 2D] — 기공률이 아니다.
> · **Heckel 꼴** [카드 산술]: 재계산 (앵커 9.5 %) P_y ≈ 232 MPa · 앵커 5–15 % → 128–340 MPa · S11 그대로면 ≈1280 MPa — 앵커 없이는 P_y 를 정하지 못한다 (`lee2025` 294–344 · 우리 DEM 138 MPa) · 감압 두께 · 되돌아옴 숫자 없음 (언로딩 대조점 아님).

> 2026-11-12 추가 — `park2025_high_loading_cathode_cam_ratio_coordination_chemomechanics` (Park 외, ACS Nano 19 (24), 22262–22269, 2025 · 실험 + 2D 선형 탄성 메조 모델 · DEM 없음) — **같은 계 (LiNbO₃ 코팅 NCM811 + NEI Li₆PS₅Cl + C65 3 phr) 에서 CAM 질량비만 70:30 · 80:20 · 85:15 로 바꾼 복합 양극 (셀 전체 300 MPa 2 분 조립)** 의 XCT 상 분율.  ⛔ "공극" = **공극 + 탄소** (탄소가 가벼워 분할에서 못 가름 · p.3) · 복셀 0.65 µm · 진밀도 분모 없음 · 촬영 때 압력 (적층압 50 MPa 유지 여부) 미인쇄 → 절대값 전이 0 건.
> · **조성 → 공극 + 탄소 (방향)**: 14.7 → 18.1 → 23.3 % · NCM 부피 0.391 → 0.506 → 0.500 (그림 2d 인쇄) — 우리 LHS-130 DEM (같은 질량비 축 `am_pct` 70 · 80 · 85) 의 정확 합집합 공극 중앙 7.3 → 10.5 → 14.2 % 와 **방향 같음** (값은 탄소 · 연산자 · 상태가 달라 대조 불가) [우리 · 작업 가지 `docs/data/lhs_handover_20261001.csv` 읽기].  저자 해석: SE 가 적으면 *"less effective filling of the interstitial voids between NCM particles during electrode densification"*.
> · XCT 의 NCM 몫 0.458 · 0.620 · 0.652 는 질량비 + 진밀도 (NCM811 4.77 [다른 카드] · LPSCl 1.64 랩 표준 / 1.87 랩 표준과 다른 문헌 값) 로 계산한 띠 (0.445–0.478 · 0.579–0.611 · 0.661–0.690) 와 ±0.04 안 — 저자의 "aligns well" 은 그 범위에서 선다 (원문은 진밀도를 인쇄하지 않았다).  압력별 기공 · 탈압은 없다 (한 조립 압력).

> 2026-11-12 추가 — `zhou2019_solvent_engineered_argyrodite_li6ps5x_conductivity` (Zhou 외, ACS Energy Lett. 4, 265–270, 2019 · 실험 · 모델 없음) — **랩 표준 "LPSCl 진밀도 1.64" 사슬의 원전 한 고리** (`beutl2024` [37]).  ⛔ 용매 공학 (THF + 에탄올) 액상 합성 · 550 °C 결정화 Li₆PS₅Cl (결정 아지로다이트 77(5) wt% + Li₃PO₄ · LiCl · Li₂S) · 펠릿 한 조건 (100 mg · ⌀10 mm · 2 tons ≈250 MPa [카드 산술 · 미터 톤 가정] · 3 min · 두께 측정 상태 [미확인]) → 절대값 전이 0 건.
> · **원문 (SI p.S4)**: *"the relative density of the pellets was around 99%; this vale was calculated from the sample geometry and mass and compared to the theoretical density of Li6PS5Cl (1.64 g•cm-3) and Li6PS5Br (1.90 g•cm-3)."* — 라벨 **theoretical** (crystallographic 아님 — 그 이름은 `tron2023` · `beutl2024` 가 붙였다) · 계산식 · 격자 · Z · 인용 · 측정 **없음** → 1.64 의 계산 경로는 원전에서도 [미확인].  같은 논문 Table S1 a 9.8598(3) Å (F-43m · Z 4) → **1.860** · Br 9.9855 Å → 2.087 (인쇄값과 0.882 · 0.910 배) [카드 산술 · 판정 아님 — 랩 표준 고정].  정본 카드 가운데 원 논문이 1.64 를 직접 인쇄한 가장 이른 자리 (2018-11 온라인 · 정본 grep 기준).
> · **분모 하나의 크기**: 원문 '≈99 %' 의 겉보기 밀도 1.624 g/cm³ 를 자기 격자 ρ_X (1.860) 로 나누면 87.3 % (공극 12.7 %) [카드 산술] — 위 10-14 묶음 (≈11 %p) · `doux2020_pressure_effects_sulfide_se_jmca` (≈10 %p) 와 같은 크기.  ⚠ 이 논문 Cl 펠릿 숫자 (100 mg · 34 Ω · 2.4 mS/cm → σ = L/(R·A) 역산 0.641 mm → 1.987 g/cm³) 는 '99 % of 1.64' 와 닫히지 않는다 (Br 은 닫힘: 1.90 의 97.6 %) — 이 상대밀도를 결과 전 대조 · 맞춤 표적으로 쓰지 않는다.
> · 압력별 기공 · Heckel · 탈압 · 입경 숫자 없음 (SEM = 시야 ≈40 µm 보다 큰 치밀한 덩어리) · σ_ion 2.4 mS/cm (300 K · total) 은 σ_grain 3.0 (`CL-91`) · 보고 σ₀ 1.5 사이의 펠릿 값 (B 축 대조 후보 · 표지 필수).

> 2026-11-12 추가 — `benhadjali2025_cgmd_calendering_to_3d_electrochemistry_assb_cathode` (Ben Hadj Ali 외, J. Power Sources 630, 236131, 2025 · 계산만 · 실험 대조 없음) — 같은 습식 NMC622 / LPSCl / CBD 사슬의 CGMD 압연 구조 셋 (두께 46 → 36.8 → 29.9 µm = 0 · 20 · 35 % 두께 감소 · **압력 값 없음**) 의 기공 17 · 13 · 6 % (표 S1) 는 **CBD 38–40 vol% 를 고체로 센 값**이고 (1 − ε) × 두께가 38.18 → 32.02 → 28.11 µm (−16 · −26 % · 단단한 AM 몫까지 −14–16 %) 로 **보존되지 않는다** [카드 산술] — 겹침 우선순위 (AM → SE → CBD) + CBD 부피 이동 후처리 (p.3) 탓으로 보이나 원문 설명 없음 · 같은 0 % 침대가 원 논문 (`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`) 에서는 기공 35 % · CBD ≈0.20 [다른 카드] · 그림 2f 는 Cal20% 기공 12.0 % [판독] (표 13 %) → 압밀 앵커로 쓰지 않는다 · 우리 ε_sphere ↔ ε_union (질량 보존) 규약과 같은 부류의 함정 — 넘김 연산자마다 상별 부피 보존표를 같이 낸다.

> 2026-11-12 추가 — `meyer2017_calendering_compaction_resistance_line_load_exponential_model` (Meyer 외, J. Mater. Process. Technol. 249, 172–178, 2017 · 실험 + 현상 맞춤 식 · 입자 계산 없음) — **압연 선하중 ↔ 압연 뒤 코팅 밀도의 지수 포화 식 ρ_C = ρ_C,max − (ρ_C,max − ρ_C,0)·exp(−q_L/γ_C) 와 "compaction resistance" γ_C 의 원전.**  ⛔ 액체 LIB 코팅 (NCM 86 wt% · 바인더 6 / 흑연 85 wt% · 바인더 10 · 압연 전 기공 57 · 61 %) · **선하중 (N/mm) 이지 압력이 아니다 — 원문에 환산 없음** · **압연 뒤 (하중을 뺀 뒤) 값** → 우리 300 MPa · 누른 채 값과 나란히 놓지 않는다.
> · **값 (표 2 · Fig 8 범례 [인쇄])**: γ_C NCM 양극 292 ± 9 / 309 ± 45 · 흑연 음극 126 ± 26 / 144 ± 24 N/mm (2 / 5 m/min — 속도 차 무의미) · 끝점 ρ_C,max 3.21 / 3.16 · 1.71 / 1.74 g/cm³ · 기공률 꼴 (5 m/min) 외삽 최소 = 양극 0.26 (기하) · 0.16 (수은) / 음극 0.18 · 0.20 · γ_C 309 · 340 / 161 · 177 N/mm.
> · **Heckel 과의 관계**: 원문은 *"reminds of the compaction equation of Heckel (1961)"* 한 문단 (유도 · Heckel 좌표 · P_y 없음).  [카드 산술] 식은 Heckel 의 한계 밀도를 진밀도 대신 자유 매개변수로 푼 꼴 (γ_C ↔ 1/K) — 이 자료를 고전 Heckel 좌표 (한계 = 혼합물 밀도) 에 놓으면 국소 1/K 가 7.6–9.8 배 변한다 (직선 없음).  우리 DEM 순수 SE Heckel (P_y 138 MPa · R² 0.965 · 4 압력) 과 수치 대조 불가 (N/mm · 재료 · 상태) — 받을 것은 **꼴의 선택 (한계 고정 ↔ 자유) 을 결과 전에 등록**하라는 것.
> · **끝점은 외삽 · 범위 의존** [인쇄 + 카드 산술]: 음극을 ≤ 181 N/mm 로 맞추면 γ_C 144 · 끝점 1.74 g/cm³, 728 N/mm 까지 넓히면 161 · 1.80 (ε 0.18) — 좁은 범위 식은 2 배 넘는 하중에서 0.03–0.04 g/cm³ 낮게 예측하고 실측 1.77 이 외삽 끝점을 넘는다.  곡선마다 5 점 · 3 수 (가중 맞춤).
> · **기공률 연산자 (단계 0)**: 같은 NCM 양극이 기하 (질량 · 두께 · 피크노미터 4.3 g/cm³) 57.0 → 26.0 % ↔ 수은 압입 (8 nm–10 µm) 49.1 → 18.3 % [판독] — 차 5.3–10.3 %p.  저자는 NCM 입자 속 닫힌 기공으로 설명하지만 분모 밀도 (피크노미터 4.3 ↔ 성분 합산 ≈3.9 [카드 산술]) 만으로도 같은 크기가 움직인다 → 복합 양극 실측과 견줄 때 NCM 밀도 (결정 ↔ 겉보기) 칸을 둔다.  표 1 의 "coating thickness" 는 집전체 포함 값 (밀도 8 % 차).
> · **압력 크기 감각 [카드 추정 — 원문 값 아님 · 인용 금지]**: 접촉 길이 √(R·Δh) (R 225 mm) 로 평균 ≈7–220 MPa · 체류 30–155 ms.  같은 식을 **압력** 축으로 황화물 SE 에 쓴 값은 `heck2026_densification_sulfide_se_binder_scalable` (β-Li₃PS₄ 가루 in-die γ_c 0.32 GPa · 시트 out-of-die 26–61 MPa).

> 2026-11-12 추가 — `paulick2015_particle_contact_stiffness_two_particle_method` (Paulick · Morgeneyer · Kwade, Granular Matter 17, 83–93, 2015 · 실험 · 계산 없음) — **접촉강성을 '재는' 쪽의 눈금** (우리 E_eff 1.35 GPa = 층에 맞춘 값과 지위가 다르다).  ⛔ 소다석회 유리 구슬 0.8 · 1.5 · 3.0 mm · 최대 80 N · 준정적 한 접촉 — **값 전이 금지 · 방법만**.
> · **방법**: 한 알 (벽–입자–벽) 과 두 알 (벽–입자–입자–벽) 을 같은 시험기로 누르고 **같은 힘에서 변위를 빼** 입자–입자 접촉만 남긴다 (식 6–8 · p.86–87).  한 알 변위는 Hertz (유리–강철 접촉 2 개) 의 1.30–1.49 배이고 초과분 8.3–9.5 µm 가 크기와 무관하다 [판독 + 카드 산술] = '단일 입자 압축 강성' 에 판 · 장치 몫이 섞인다는 실례.
> · **접촉 하나의 Hertz 이탈은 수십 %**: 80 N (겹침 = 지름의 0.68 · 1.11 · 2.45 %) 에서 두 입자 접촉 변위 ÷ Hertz = 1.27 (3.0 mm) · 0.83 (1.5) · 0.79 (0.8) [판독 + 카드 산술] · 원문은 1.5–5 N 부터 비탄성 (p.92).  우리 순수 SE DEM 평균 겹침 (지름의 11–12 %) 은 이 실험 범위의 4.5–18 배 깊다 — 18 배 연화는 접촉 측정이 아니라 층 맞춤에서 온 수라는 구분을 여기에 건다.
> · **강성을 적을 때의 함정**: 원문은 강성을 접선 (식 5 · dF/dδ) 으로 정의하고 그림에는 할선 (F/δ) 을 그렸다 (Hertz 곡선만 접선) [판독 + 카드 산술] — Hertz 에서 둘은 1.5 배 다르다.  3.0 mm 인쇄 값 (두 입자 1.36 → 3.96 · 한 알 2.15 → 2.85 × 10⁶ N/m · p.89) 은 할선이고, 같은 정의로는 Hertz 대비 0.79 (할선) · 0.97 (접선).
> · **인용할 문장** (속도용 강성 감소의 관행과 위험 · p.85): *"the particle contact stiffness is often reduced in order to reduce the simulation time [39] … a reduced contact stiffness, or reduced Young's modulus, can influence the simulation result in an undesirable manner"* — ⚠ 우리 연화는 속도용이 아니라 층 맞춤이다 (`paulick2015_elastic_particle_properties_dem_review` 의 라벨 (a) ↔ (b)).
> · 첫 가압 ↔ 재가압: 두 입자 접촉 끝 강성 5.15 → 6.48 × 10⁶ N/m (5 회 · 4 번째에서 포화) · 첫 제하 뒤 잔류 변위 ≈3.3 µm [판독] — 이력형 접촉 법칙 (hooke/hysteresis) 이 그리는 현상의 접촉 수준 실측 (유리).  ⚠ 'micro yield pressure' 796 MPa 는 R\* 선택에 따라 2 배 (1,592 MPa) 달라져 쓰지 않는다.

> 2026-11-12 추가 — `koenig2023_wet_milling_se_ion_tortuosity_composite_cathode` (König 외, ACS Appl. Energy Mater. 6 (18), 9356–9362, 2023 · 실험 · 모델 없음) — **같은 질량비 (70:30 · 80:20 · 85:15 wt%) · 같은 압력 (392 MPa) 에서 SE 입도만 바꾼 복합 양극 공극**: HDM SE (D50 1.01 · D95 3.17 µm) 11.1 · 22.7 · 21.3 % ↔ LWM SE (0.79 · 1.25 µm) 9.4 · 13.5 · 20.2 % (표 1 · Li₅.₃PS₄.₃ClBr₀.₇ 유리-세라믹 + NCM85 다결정 3–6 µm · 탄소 없음).
> · **연산자**: 20 mg · ⌀10 mm PEEK 관 · 392 MPa 펠릿의 **캘리퍼 두께** (하중 뺀 뒤로 읽힘) + **추정 진밀도** (NCM 4.81 = NCM80/15/5 문헌값 · SE 2.01 = 음이온 몰부피 규칙) · n = 1 · 두께 1 µm 반올림 → ±0.5 %p [카드 산술].
> · ⚠ **같은 측정의 두 정의**: 본문 식 (6) · (8) 인쇄 꼴과 SI 표 S2 'ε_void' (0.103 … 0.294) 는 **공극비 V_void/V_solid** · 표 1 은 참 기공률 1 − V_solid/(d·A) (6/6 재현 [카드 산술]) — 표 S2 를 옮기면 공극을 1.1–1.3 배 크게 쓴다.
> · 우리 쪽: real_14 DEM ε_sphere 15.6 % (300 MPa · 누른 채 · 고체 중 SE ≈26–27 %) ↔ 이 논문 85:15 (고체 중 SE 30 %) 21.3 / 20.2 % (뺀 뒤 · 392 MPa) — 상태 · SE · AM 크기가 달라 판정 없이 나란히.  "작고 좁은 SE → 낮은 공극" 방향은 `jeong2024_…` (11 vs 16 %) 와 같다 · 차이는 80:20 에서만 크다 (−9.2 %p · 나머지 −1.1 · −1.7 %p).  SI 표 S1 Li₆PS₅Cl 밀도 1.86 g/cm³ = **랩 표준 1.64 와 다른 문헌 값** (출처 Dewald 2019 · 판정 아님).

> 2026-11-12 추가 — `song2025_insitu_ct_dem_cathode_calendering_nominal_stress_breakage` (Song 외, Powder Technol. 453, 120667, 2025 · in situ X 선 CT 압입 + CT 기반 등가 구 DEM · 액체 LIB 양극 · SE 없음 · 이하 [Song25CT]) — **AM 골격만의 '누른 채' 기공 계열과 기공률 연산자의 실례.**  NCM9055 (D50 9.43 µm) 95 : 2.5 : 2.5 양극을 지름 200 µm 평두 (원뿔대) 압자로 누른 채 CT (화소 0.5 µm) 다섯 단계: 두께 87.5 → 74.5 → 66.5 → 50 (그림으로는 ≈54.6) → 44 µm · 힘 0 → 751 → 1,310 → 2,853 → 5,640 mN [판독] (평두 면 평균 압력 상한 ≈24 → 42 → 91 → 180 MPa [카드 산술] — 원문은 압력으로 적지 않는다) · ε_pore+binder (활물질 아닌 것 = 기공) CT 56.0 → ≈49 → 39.0 → 35.7 → 25.0 % ↔ DEM 56.0 → 48.9 → 43.1 → 31.4 → 27.7 % [판독].
> · ⚠ **연산자**: DEM 기공률은 겹침을 한 번만 센 값 — 구 부피 합 (고체 보존) 으로는 단계 E 가 12.5 % 라 **15.2 %p** 갈린다 [카드 산술] · CT 고체 기둥 (1 − ε)·t 는 +5 % (C) … −14 % (E) 로 보존되지 않는다 (저자: D · E 는 파쇄 · 기공 붕괴로 *"analytically meaningless"*) → 두 기공률의 '일치' (차 ≤ 4.2 %p) 는 고체를 보존하지 않는 연산자끼리의 일치다.  AM 부피 분율 (보존 가정) 이 0.64 를 넘는 압축비 ≈31 % 뒤는 겹침 (DEM) · 파쇄 (실물) 로만 치밀해진다.
> · 우리 쪽: ε_sphere 통일 규약 (복합 real 계열에서 ε_union 과 ≈1.5 %p 차) 을 반대편에서 보여 주는 예 — **ε_union − ε_sphere 가 커지는 것 = 점접촉 구 모델이 유효 범위를 벗어났다는 표지.**  ⛔ 값 전이 금지 (SE 없음 · 다이가 아닌 압입 · 제 3 상을 기공으로 셈 — 랩 표준 순수 SE 10–13 % · 1.64 g/cm³ 옆에 놓을 양이 아니다).

> 2026-11-12 추가 — `morrissey2013_eepa_elastoplastic_adhesion_dem_iron_ore_fines_thesis` (Morrissey, PhD thesis, Univ. Edinburgh 2013 · EDEM 3D DEM + EEPA (비선형 n = 1.5) · 철광석 미분 응집체를 대표하는 meso 입자 (반지름 0.85–2 mm) · ≤ 120 kPa · 이하 [Morr13]) — **강성 하나로 두 벌크 목표를 다 못 맞춰 무르게 고른 보정의 다른 사례**: 구속 압축의 벌크 강성 · 밀도에는 G ~10⁸ Pa 가 필요한데 (*"a shear modulus of the order of approximately 10⁸ Pa would be required to represent the bulk confined behaviour"* p.189) 유동 함수 (압밀 뒤 무구속 강도) 에 맞추려고 G 2.5 × 10⁶ Pa (E 6.13 MPa) 를 골랐다 (p.191 · p.216) = 40 배 [카드 산술] — 접착이 소성 겹침 (∝ 1/k₁) 에 묶여 강성을 올리면 같은 응력에서 겹침이 작아지고 유동 함수가 평평해지기 때문 (그림 7.7 · p.191).
> · 우리 쪽: 18 배 연화 (E 24 → 1.35 GPa · 300 MPa 기공에 맞춤) 와 목표 · 기전은 다르지만 '한 강성 손잡이를 두 벌크 목표가 다투는' 구조가 같다 [카드 추론] — 덱에 접착 (adhesionStiffness) 을 걸면 연화가 접착 · 되돌아옴 · 강도에도 같이 걸리는지를 부작용 목록에 넣을 자리.
> · ⚠ **연산자**: 표 6.2 · 6.10 · 6.11 의 *"Consolidated Porosity"* 는 그림의 판을 뺀 뒤 (몰드 안) 다공도와 0.001–0.007 안에서 같다 [판독-벡터 대조 · 원문은 정의 없음] — '누른 채' 가 아니다 · 같은 시료의 누른 채 ↔ 뺀 뒤 차 = 0.010–0.045 (절대) · 기공 = 1 − ρ_bulk/ρ_particle (고체 보존) · 출발 충전 방식 (정적 · 동적 · 이동 팩토리) 과 정치 기준이 압밀 값을 바꾼다 (p.144–145).
> · ⛔ 값 (DEM 압밀 다공도 0.24–0.53 · 보정 KPRS 100 kPa 0.33–0.37 · E 6 MPa) 은 철광석 meso 응집체 대리 · ≤ 120 kPa — 랩 표준 (순수 SE 300 MPa 10–13 %) 과 같은 축이 아니다.

> 2026-11-12 추가 — `meyer2018_calendering_process_model_active_material_mass_loading` (Meyer 외, J. Energy Storage 18, 371–379, 2018 · 실험 + 현상 맞춤 식 · 입자 계산 없음 · `meyer2017_*` 의 뒤 논문) — **압연 선하중 ↔ 압연 뒤 코팅 기공률을 맞춤 수 하나로: ε_C = ε_C,0·(p + (1 − p)·exp(−q_L/γ_C)) · 끝값 = 압연 전 기공률 × 0.4 (고정) · γ_C = μ·M_C.**  ⛔ 액체 LIB 양극 (구형 NCA / NCM 90–94 wt% · 도전 탄소 + 바인더 6–10 wt% · 압연 전 기공 42–55 %) · **선하중 (N/mm) 이지 압력이 아니다 — 원문에 환산 없음** · **압연 뒤 (하중을 뺀 뒤) 값** · 되돌아옴 측정 없음 → 우리 300 MPa · 누른 채 값과 나란히 놓지 않는다.
> · **값**: 활물질별 (223 g/m² · 94 wt%) γ_C NCA-80/20 220 ± 29 · NCA 310 ± 25 · NCM811 230 ± 22 · NCM622 305 ± 21 · NCM111 297 ± 36 N/mm [판독 Fig 6] = μ 0.99 · 1.40 · 1.04 · 1.36 · 1.33 kN·m/g [인쇄 표 3] · 부하별 (NCM111 90 wt% · 80–284 g/m²) γ_C 98 → 371 N/mm [판독] · μ 1.31 ± 0.03 kN·m/g [인쇄] · 닿은 최소 기공률 0.19–0.24 (No.1–12 · 마지막 선하중 ≈300–867 N/mm) [판독].
> · **끝값 0.4 의 지위**: 원문은 같은 크기 구의 단순 입방 47.64 % → 입방 조밀 25.95 % 의 비 0.54 에서 출발해 실측에 맞춰 0.4 로 낮췄다 (*"an appropriate estimation of practical use"*) — 구형 활물질 · 첨가제 ≤ 10 wt% · M_C > 80 g/m² 한정 · 다른 세 전극은 0.33 (NCM + 도전 흑연) · 0.60 (LMO) · 0.29 (흑연).  [판독 + 카드 산술] No.1–12 에서 달성 최소 ÷ 압연 전 = 0.447 (0.427–0.471) · 외삽 최소 ÷ 압연 전 = 0.398 → 0.4 는 **점근값** (닿은 값 아님) · 닿은 최소에서 활물질 부피 분율 0.58–0.68 (무작위 조밀 충전 근처).
> · **맞춤 품질**: 범례 reduced χ² 2.2–4.0 (활물질 다섯) · 0.19–5.8 (부하 일곱) · [카드 산술] 한 지수는 낮은 선하중 (≤ 55 N/mm) 에서 0.02–0.04 높고 중간에서 0.01–0.02 낮다 (초기의 빠른 감소 = 저자 말로 재배열 단계) · Fig 10 의 R² 0.996 은 원점 통과 맞춤의 비중심 값 (평균 기준 0.948).
> · **γ_C 는 재료 상수가 아니다**: 부하에 비례 (80 → 284 g/m² 에서 98 → 371 N/mm) — 압연 문헌의 N/mm 는 부하가 다르면 서로도 못 견준다.  앞 논문 양극 (양면 451 = 한 면 225.5 g/m²) 의 292–309 N/mm ÷ 한 면 부하 = 1.29–1.37 kN·m/g = 이 논문 NCM111 의 μ [카드 산술].
> · **기공률 분모 (단계 0)**: 앞 논문의 NCM 양극이 여기서 No.13 으로 다시 나오는데 압연 전 0.57 → 0.521 · 최소 0.26 → 0.176 으로 달라졌다 — 혼합물 고체 밀도 4.3 (성분 밀도의 질량 가중 산술 평균 4.26) → 3.84 g/cm³ (부피가 더해지는 평균) 에 해당 [카드 산술 · 원문은 말하지 않는다] → 앞 논문의 '수은 압입보다 ≈8 %p 높다 = 닫힌 기공' 은 분모 밀도로 설명된다.  복합 양극 실측과 견줄 때 ρ = (Σ w_i/ρ_i)⁻¹ 인지를 칸으로 둔다.
> · **압력 크기 감각 [카드 추정 — 원문 값 아님 · 인용 금지]**: 접촉 길이 √(R·Δh) (R 215 mm · 단면 코팅 45–125 µm) 로 마지막 점 평균 ≈150–310 MPa.  우리 DEM 순수 SE Heckel P_y 138 MPa · MPM σ_y 0.30 GPa 를 보정 · 반증할 숫자는 없다 (SE 없음).

> 2026-11-12 추가 — `cottrino2013_insitu_xct_granulated_alumina_die_compaction` (Cottrino 외, Mater. Charact. 81, 111–123, 2013 · 분무 건조 나노 알루미나 과립 · 흑연 금형 ⌀3.5 mm 안에서 꺼내지 않고 단계별 X 선 단층 촬영 · 복셀 2.5 µm · 7 → 113 MPa · 계산 없음 · 이하 [Cottrino13]) — **영상 기공률이 '문턱보다 큰 기공의 분율' 임을 한 시료 안에서 보여 주는 실례 (전지 재료 아님 · 값 전이 금지 · 방법만).**  2 µm 보다 큰 기공 (높이 여섯 구간 평균): 바인더 없음 R.H. 5 = 30.2 → 12.8 → 6.4 → 2.75 → … → 0.67 % (7 → 13 → 19 → 27 → 110 MPa) · 바인더 있음 R.H. 90 = 41.3 (처음) → 37.6 → 15.1 → 6.4 → … → 1.45 % (8 → 19 → 27 → 112 MPa) [판독 · Fig 10] · 같은 구간의 시료 높이 2.17 → 1.63 mm (비 0.748) · 2.58 → 1.56 mm (비 0.605) [판독 · 구간 간격 × 6].
> · ⚠ **연산자**: 기공 아닌 상의 기둥 (1 − ε)·H 가 보존되지 않는다 — 7–28 MPa 사이에서 첫 상태보다 +4 … +20 % 로 가장 크고 110 MPa 까지 8–12 % 준다 [카드 산술] = 과립이 깨지는 구간에서는 보이던 기공이 없어진 것이 아니라 해상도 아래로 잘게 나뉘고, 27–28 MPa 뒤 높이 감소 (10–17 %) 의 53–83 % 는 영상이 못 보는 기공 몫이다.  인쇄된 충전 밀도 34.5 % (한 배치) 를 가정으로 얹으면 112 MPa 에서 전체 기공 ≈43 % 가운데 영상이 보는 것은 1.45 % [카드 산술 · 가정].  저자도 *"its size is of tens of nanometer so it is not detected in our measurement"* (p.122) · 밀도 지도는 회색값 미보정이라 *"a density comparison sample-by-sample or pressure-by-pressure is not possible"* (p.113) · 압밀 곡선 · 상대밀도 · 힘–변위는 실려 있지 않다.
> · 우리 쪽: [Song25CT] 줄의 '고체 기둥 보존' 검사와 한 묶음 (그쪽은 DEM 겹침, 이쪽은 영상 해상도) · `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` (LPSCl · 기공 부피의 90 % 가 1 µm 아래) 와 같은 교훈 — 영상 · 복셀 기공률을 랩 표준 (순수 SE 10–13 % · 진밀도 1.64) 옆에 놓으려면 **세는 기공의 최소 크기** 를 같이 적는다.  ⚠ 이 논문의 Py (밀도–log 압력 곡선의 첫 꺾임 = 과립 강도 · 1.5–5 MPa · Table 2) 는 Heckel 의 P_y = 1/K (우리 DEM 순수 SE 138 MPa · `lee2025_heckel_argyrodite_powder_densification_nanoindentation` 294–344 MPa) 와 정의가 다르다 — 같은 표에 놓지 않는다.

> 2026-11-12 추가 — `yano2024_eepa_binary_mixture_plasticity_compression_dem` (Yano · Ohsaki · Nakamura · Watano, J. Soc. Powder Technol., Japan 61 (2024) 144–153 · EDEM 3D + EEPA (n 1.5) · 단분산 50 µm 구 3,077 개 · 물성은 모두 NCM111 (E 만 계산 부하로 절반 71 GPa) · λp 0.38 '탄성' / 0.70 '소성' 의 이원 혼합 · 300 MPa → 0.02 s 유지 → 제하 · 이하 [Yano24]) — **연화하지 않은 접촉 소성 DEM 의 300 MPa 공극 = 0.31–0.38** (중앙 0.8 영역 · 시점 [미확인] · Vp 1 → 0) ↔ 같은 그룹의 NCM–Na₂SO₄ (모델 SE) 정제 실험 0.26–0.29 [벡터 판독] — 실험에 0 맞춤 · 저자는 차이를 재배열 (초기 충전) · 형상 · 균열 · 입도 분포 무시 탓으로 둔다 (p.150).
> · 우리 쪽: frame [2] (*"연화 안 한 강체구 + 접촉 소성만으로는 성기다"*) 와 같은 방향의 외부 사례 · ★ **함정**: E₂ (제하) 고정에서 λp 0.38 → 0.70 은 하중 강성 k₁ 을 2.07 배 낮춘다 (E₁ = (1 − λp)E₂ · 식 6 · 그림 1 벡터 판독으로 확인) → '소성 입자가 많을수록 더 눌린다 (300 MPa 진변형률 −0.18 → −0.26)' 에 **하중 연화가 섞여 있다** — 우리 18 배 연화와 견줄 때 문헌이 E₁ · E₂ 중 무엇을 고정했는지 먼저 본다 [카드 추론].
> · 혼합 규칙: 공극 · 배위수가 순물질 끝값의 선형 보간으로 거의 맞음 (배위수 ≤ 0.8 % · 공극 ≤ 0.016 [카드 산술]) · 접촉 종류 몫 = 무작위 혼합 이항 기대값 (±2.3 %p) — 같은 크기 · 강성비 2 배 조건.
> · ⛔ 값 (공극 · 변형률) 은 NCM 물성 가상 입자 · 단분산 · 모델 물질 — 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 같은 축이 아니다 · 실험 공극 측정법 · 진밀도 [미확인].

> 2026-11-12 추가 — `yano2023_eepa_bimodal_size_plasticity_compression_dem` (Yano · Ohsaki · Nakamura · Watano, Adv. Powder Technol. 34 (2023) 104245 · EDEM 2019 3D GPU + EEPA (n 1.5) · NCM111 물성 구 (E 만 계산 부하로 절반 71 GPa) 의 **크기 이원** 50 / 12.5 µm (크기비 4 · 대조 = 단분산) · 작은 입자 부피 몫 Vf 0 · 0.1 · 0.3 · 0.5 · λp 0 · 0.38 · 0.5 · 0.7 을 계산마다 **모든 접촉에 같게** · 400 MPa → 0.02 s 유지 → 제하 · 실험 없음 · 이하 [Yano23] · [Yano24] 의 ref [22]) — **연화하지 않은 접촉 소성 DEM 의 400 MPa 공극**: 그림 7 (중앙 0.8 원통 · 시점 미기재 — 뺀 뒤로 보인다 [카드 추론]) 단분산 0.421 · 0.379 · 0.351 · 0.300 (λp 0 · 0.38 · 0.5 · 0.7) · 크기 이원 최저 0.286 (λp 0 · Vf 0.3) · **0.198 (λp 0.7 · Vf 0.5)** [벡터 판독] · SI 그림 S3 (단분산 λp 0) 충전 0.52 → **400 MPa 누른 채 0.222–0.245** → 뺀 뒤 0.366 [벡터 판독].
> · ★ **소성이 작은 입자 최적 몫을 옮긴다**: 공극 최소 Vf = 0.3 (λp 0 · 0.38) → 0.5 (λp 0.5 · 0.7) — 저자: 작은 입자의 두 효과 (빈틈 채움 ↔ 큰 입자 자리를 성긴 작은 입자 덩어리가 대신) 가운데 뒤의 것이 소성에서 약해진다 · ⚠ E₂ 고정이라 λp ↑ = 하중 강성 (1 − λp) 배 (λp 0.7 = 3.3 배 무름) — [Yano24] 줄과 같은 함정.
> · ⚠ **시점 함정**: 그림 10a (λp 0 단분산) 의 접촉당 면적 0.117 µm² → 겹침 1.49 nm = EEPA 점착 평형 겹침 (|f₀|/k₁)^(2/3) 1.51 nm · 그림 8 배위수 4.18 = SI phase 3 (뺀 뒤) 4.16–4.25 ≠ phase 2 (누른 채) 8.94–9.30 [카드 산술] → 이 논문의 공극 · 배위수 · 면적은 **뺀 뒤 값** 으로 읽고 우리 DEM real_14 15.6 % (판 고정 뒤 · 판을 빼지 않음) 와 같은 칸에 두지 않는다.
> · ⛔ 값 = NCM 물성 가상 구 · 400 MPa · 중앙 영역 · 다이 0.9 mm (= 18 d_c) — 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 같은 축이 아니다 · Heckel 원문 없음 (카드가 층 평균을 다시 만든 P_y 406–2243 MPa 는 모델 지표 · 인용 금지).

> 2026-11-12 추가 — `dixit2022_isostatic_pressing_ssb_large_scale_manufacturing_review` (Dixit · Beamer 외, ACS Energy Lett. 7, 3936–3946, 2022 · Focus Review + 자체 시연 한 건 + 기술경제 스프레드시트 · 계산 없음 · `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` 의 참고 [12]) — **등방 가압 (CIP · WIP · HIP) 의 기준 리뷰인데 '같은 압력의 단축 ↔ 등방' 대조 값은 없다.**  ⛔ 자체 시연 = **안티페로브스카이트** 펠릿 (350 °C 용융 급랭 · LPSCl 아님) · 기공 = 방사광 단층 분할 값 (진밀도 기준 아님) · 문헌 모음 = 산화물 · NASICON 의 등방 성형 (+ 소결) 값 → 랩 표준 (순수 LPSCl 300 MPa 10–13 % · 진밀도 1.64) 과 나란히 놓지 않는다.
> · **값 (자체 시연)**: 단축 그린 펠릿 ~12 % (압력 · 유지 미기재 · 본문 한 줄) → CIP 414 MPa · 상온 · 10 s ~1.8 % → WIP 345 MPa · 135 °C · 5 min 0.15 % [인쇄 p.3941 · SI p.8] — CIP · WIP 는 그린 펠릿을 **이어서 다시 누른** 순차 처리 · 압력 · 온도 · 유지가 한꺼번에 다르다 · 135 °C 는 그 재료가 녹는 350 °C 에 대해 절대온도 비 ≥ 0.65 [카드 산술] → 0.15 % 를 '등방 효과' 로 읽지 않는다.
> · **정격 창 (표 1)**: CIP 600 MPa · 20 °C (물) / WIP 500 MPa · 150 °C (기름 · 물) / HIP 207 MPa · 2000 °C (Ar · N₂) · 주기 CIP < WIP (10–20 분) < HIP (수 시간).  문헌 51 행 (SI 스프레드시트): SE 펠릿 CIP 는 200 MPa 12 행 · 300 MPa 7 행 (MPa 로 적힌 27 행 중앙 200 MPa) — 저자 *"most likely arbitrary"* · 압력 ↔ 최종 밀도 상관 없음 (CIP 22 행 r = +0.01 [카드 산술] · Fig. S3 의 200 MPa 자리 — 힘 '1000 kN' 으로 적힌 5 행 포함 — 에서 84–98 %) → **문헌의 등방 압력 ↔ 밀도 점으로 압밀 곡선 (Heckel · 캡) 을 맞추지 않는다** (재료 · 소결이 섞인 값).
> · **황화물**: SE 치밀화 값 0 건 (셀 적층 5 행뿐 — LPSCl WIP 490 MPa 두 건은 온도 · 유지 칸 빈칸 · 기공 없음) · 저자 *"Further work is needed to explore ISP processing techniques for materials like sulfides and halides"*.
> · **단축 금형 가압의 한계 (원문의 말 · 값 없음)**: 금형 벽 마찰 → 압분체 안 밀도 편차 (Fig. 1b 개념도 · refs 25, 26) · 등방은 그 마찰이 없어 *"improving the average density for a given applied pressure"* (주장 · refs 29–31).  ⇒ 우리 DEM 침대 (가로 주기) · MPM RVE 는 금형 벽 마찰이 없는 단축 변형 — 랩 금형 펠릿 평균과 견줄 때 벽 마찰 몫이 계통 차로 남을 수 있다 (크기 미상 · 펠릿 두께 / 지름 · 펀치 · 윤활을 대조 칸에) [카드 추론].
> · **정본의 등방 ↔ 단축 자료를 나란히 놓으면** (각 카드에 적힌 내용으로 · 원 논문 재확인 아님): 이 논문 (414 · 345 MPa ↔ 미기재) · `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` (400 MPa · 80 °C ↔ ≈116 MPa) · `ketter2025_resistor_network_models_predict_transport_properties` (단축 370 → 등방 500 MPa 순차) 는 같은 압력이 아니다.  ★ **같은 압력의 실험 짝이 설계에 들어 있는 카드는 `interfacial_impedance_formulation_assb_cathode` (Choi 2024 · NCM / NCA + LPSC 복합 양극) 하나** — UP-C (단축) · IP-C · IP-P (등방) × 300 · 400 · 500 MPa (그 카드 §5.3 · Fig 4c–f) 인데 그 카드에 값으로 옮겨진 것은 끝점 (UP-C 300 ≈8,700 ↔ IP-P 500 MPa 2,650 Ω·cm · IP-P 500 MPa 기공 0.046) 뿐 → 같은 압력 짝의 숫자는 그 논문 Fig 4 재판독이 필요하다.  계산 쪽 선례 = `martinbouvard2003_dem_composite_cold_compaction` (무른 + 단단한 구 혼합을 등방 · 금형 두 하중으로 · 구속 계수 K_h ≈1.3 / 1.8 ↔ K_cd ≈1.3 / 1.6).  ⇒ '등방이라서 더 조밀하다' 는 문장은 이 리뷰가 아니라 Choi 2024 의 같은 압력 짝을 읽은 뒤에 쓴다.

> 2026-11-12 추가 — `hayashi2025_wip_temperature_void_xct_wet_process_ncm111_lpscl_cathode` (Hayashi 외, J. Jpn. Soc. Powder Powder Metallurgy 72, S1167–S1173, 2025 · LiNbO₃ 코팅 NCM111 + Li₆PS₅Cl + 아세틸렌 블랙 + 바인더의 슬러리 도포 시트 74 : 23 : 3 wt% · **등방 (WIP) 600 MPa 하나** · 상온–190 °C · 유지 1 s–1 min · 감압 뒤 싱크로트론 CT (화소 0.65 µm) · 계산 없음 · 이하 [Hayashi25]) — **복합 양극 시트의 등방 가압 뒤 영상 기공 (압력 축 없음 · 단축 대조 없음 · 값 전이 금지 · 방향만).**  "void ratio" (= 기공 + 탄소로 분류된 복셀 ÷ 전체 복셀) 가압 전 0.191 → 상온 0.057 · 100 °C 0.042 · 150 °C 0.039 (유지 60 s) [판독 · 벡터 그림] · 두께 169 → 103.0 · 97.5 · 94.7 µm (본문 "≈170 → ≈104 → 94") · 100 °C 에서 유지 1 · 30 · 60 s = 0.087 · 0.036 · 0.029 / 두께 94.5 · 99.0 · 97.5 µm (두께는 1 s 에 끝남 · 본문 "95 µm").
> · ⚠ **연산자**: 이 값은 전체 기공이 아니다 — 범주 그림의 AM 기둥 (AM 면적 분율 × 두께) 은 가압 전후 49.5 ± 2.5 µm 로 보존되는데 [판독 · 카드 산술] '기공 아닌' 기둥 (1 − void)·t 는 137 → 86–97 µm 로 준다 = 가압 전 'SE 갈래' 의 절반쯤이 화소 0.65 µm 가 못 가른 잔 기공이다.  두께 감소 (−39 … −44 %) 가 요구하는 가압 전 기공은 ≥ 0.39–0.44 인데 CT 는 0.19 를 본다.  같은 조건 (100 °C · 60 s) 의 값이 두 그림에서 0.042 ↔ 0.029 · 조건마다 시료 하나 · 질량 · 진밀도 · 상대밀도 없음.
> · 우리 쪽: 일축 300 MPa · 무바인더 분말 · ε_sphere 15.6 % (real_14) · 랩 표준 순수 SE 10–13 % 와 **같은 표에 놓지 않는다** (등방 · 600 MPa · 바인더 시트 · 영상 갈래 분율 + 탄소 · 감압 뒤).  [Cottrino13] · [Song25CT] 의 '기둥 보존' 검사와 한 묶음 — 이번엔 전지 재료 (NCM + LPSCl) 의 실례.  등방 ↔ 단축의 직접 대조는 이 논문에 없다 (`benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` · `interfacial_impedance_formulation_assb_cathode` 를 볼 것).

> 2026-11-12 추가 — `kawaguchi2018_dry_coating_model_se_particle_powtec` (Kawaguchi · Nakamura · Watano, Powder Technol. 323, 581–587, 2018 · 온라인 2016 · 실험 · 모델 물질 Na₂SO₄ + NCM111 · 계산 없음 · 같은 그룹 `kawaguchi2017_dry_coating_parametric_na2so4_model_se` 의 ref 18) — **같은 두 재료 · 같은 압력 (360 MPa) 에서 혼합 상태만으로 복합 공극이 0.202 → 0.174 → 0.121** (진동 혼합 1 min · 막자 혼합 30 min · 건식 충격 코팅 16,000 rpm 5 min · n = 3 · 막대 = 최대–최소 [판독 Fig. 11]).  ⛔ 모델 물질 (Na₂SO₄ ≠ 황화물) · 압력 한 점 · 높이를 잰 시점 (누른 채 / 뺀 뒤) 미기재 — 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) · real_14 15.6 % 와 값으로 견주지 않는다.
> · 원문 해석: 진동 혼합 분말은 *"void spaces between NCM particles remained due to agglomeration of NCM particles"* (p.587) · 코팅 분말은 *"in spite of lower net amount of Na2SO4"* 가장 낮다 ⇒ 복합 압밀의 **출발 배치 (AM 응집 ↔ 분산) 가 1 차 변수** — 우리 DEM 침대의 무작위 삽입은 한 가지 배치뿐이다.
> · ⚠ **분모**: 코팅 뒤 순 Na₂SO₄ 20.24 wt% (투입 30 wt% · ICP-AES [인쇄 p.585]) → 이론 밀도 4.126 ↔ 3.867 g/cm³ (6.7 %) — 코팅 분말의 0.121 이 투입 조성으로 셈한 값이라면 순조성 기준은 0.176 (막자 혼합과 같다) [카드 산술] · 어느 쪽인지 원문에 없다 → 실험 대조 칸에 "혼합 · 코팅 뒤 순조성" 을 적는다 (단계 0).
> · 출발 (탭) 상대 밀도 0.27 · 0.35 · 0.26 → 360 MPa 상대 밀도 0.80 · 0.83 · 0.88 [카드 산술 — Table 2 · Fig. 11] = 출발 밀도 순서 ≠ 끝 밀도 순서 (원문 *"difference in the compressibility"*).
> · 황화물 SE 의 압입 값 (모델 물질 선정 근거 · SI) 은 C 절 같은 날 줄.

> 2026-11-12 추가 — `choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition` (Choi 외, ACS Appl. Mater. Interfaces 10, 23740–23747, 2018 · 실험 · 모델 없음) — **Shi 2019 Fig 7a 의 'Φ 0.1–0.2 = 실험 보고 복합 양극 기공' 의 출처 [29] 원문.**  습식 시트 (o-자일렌 · 에틸 아크릴레이트 바인더) LiNbO₃ 코팅 NCM622 (d50 4 µm) : LPN821 = (Li₂S)₈(P₂S₅)₂(Ni₃S₂)₁ (d50 6 µm) : C65 : 바인더 = 67.6 : 29.0 : 1.4 : 2.0 wt% · **231 MPa 적층** · 2032 코인 셀 **1 회 사이클 뒤 완전 방전 · 분해** → FIB-SEM 5263 µm³ (100 장 × 100 nm) 회색조 4 상 분할.
> · **기공 = 한 값 14.99 %** (Table 2 · 원문 *"approximately 15%"*) — Shi 의 0.1 · 0.2 끝값과 *"previously reported densities"* 는 원문에 없다 (밀도 숫자 0 개).  ⛔ 상태 = 압력 뺀 뒤 + 사이클 1 회 · 국소 부피 하나 (같은 분석 안 SE 분율 61.45 → 42.52 % · 원문) · 바인더 상 없음 · 진밀도 분모 없음.
> · ⚠ **국소 ↔ 셀**: 같은 논문의 두께 79 µm · AM 7.21 mg cm⁻² (11.099 mg · Ø 14 mm) 로는 AM 부피분율 19–20 % (NCM622 ρ 4.5–4.7 [다른 카드 `asylbekov2023_…` · `alabdali2023_…`]) ↔ FIB 40.05 % [카드 산술] — FIB 기공을 셀 기공으로 옮기지 않는다 (단계 0 의 연산자 · 대표성 칸).  원문 '입력 부피비' 58.48 : 38.37 : 3.15 는 흔한 진밀도로 재현되지 않고 측정비 (기공 뺀 50.01 : 47.11 : 2.87) 가 재현된다 [카드 산술] — 원문이 차이를 SEM 해상도로 돌린 해석은 확인 불가.
> · **AM–SE 두 상 경계 1120 µm² · 0.213 µm⁻¹** (전체 경계 면적의 15.4 % · 세 '유효' 경계 합 23.0 % = 원문 '≈23 %' [카드 산술] · 기공 경계 77 %) · AM 피복 어림 **26–35 %** [카드 산술 · 가정 둘] — 우리 real_14 Hertz 18 · Tabor 52 · 기하 16 / 49 % 와 **정의 대조 자리** (복셀 인접 ≈ 기하 '1 복셀 안' 쪽 [카드 해석]) · 값 대조 아님 · 연결도 Max(V)/ΣV (SE 0.996 · AM 0.988 · 탄소 0.333) = 우리 `se_largest_comp_frac` 꼴.
> · 우리 쪽: real_14 DEM ε_sphere 15.6 % (300 MPa · LPSCl + NCM811) 와 숫자만 가깝다 — 재료 (LPN821 · NCM622) · 공정 (습식 + 바인더 · 231 MPa) · 상태 · 연산자가 다 다르다 (`shi2019_…` L119 의 "우리 15.6 % 가 이 범위 안" 은 [29] 의 한 점 14.99 % 와의 우연한 가까움으로 읽는다).  랩 표준 (순수 SE 10–13 % · 1.64) 과 같은 표에 놓지 않는다.

> 2026-11-12 추가 — `du2025_dem_fem_force_chain_collector_damage_calendering` (Du · Zhang · Du · Yang · Zhao, J. Energy Storage 138, 118688, 2025 · EDEM 3D DEM (EEPA · 평판 근사) + 한 방향 FEM (Al 박) + 롤 압연 실험 · 액체 LIB 양극 · SE 없음 · 이하 [Du25FC]) — **AM 골격 쪽 압연의 압력–두께 · 기공 한 벌과 '기공 연산자 미기재' 의 실례.**  NMC532 : CB : PVDF = 90 : 5 : 5 (고체 부피 AM 78.9 % [카드 산술]) · 도막 ≈100 µm · 롤 지름 200 mm · 압하율 10–40 % ↔ 선하중 14 · 110 · 268 · 530 N/mm · DEM 판 압력 ≈4 → 270.5 MPa (두께 90 → 60 µm · 그림 5c [판독]) · 기공 DEM 52.0 → 48.3 → 36.5 → 27.6 → 18.9 % ↔ 실험 50.0 → 45.4 → 37.7 → 25.9 → 16.9 % (압하율 0–40 % · 그림 5d [판독]).
> · ⚠ **연산자 · 상태**: 실험 = 압연 뒤 두께 · 질량 · 진밀도 (어느 진밀도인지 미기재 — p.3 의 2.42 g/cm³ ↔ 표 1 의 4750 kg/m³) · DEM = 연산자 · 상태 미기재 · 고체 보존 기공 1 − (1 − ε₀)/(1 − 압하율) 과 DEM 이 20 · 30 % 에서 −3.5 · −3.9 %p 어긋남 [카드 산술] · 원문 '편차 3.66 % (0–100 MPa) · 0.073 % (200 MPa)' 는 정의 · 기준점 없음 (판독 맞춤 곡선 차 +4.9 · −6.5 · −17.7 · −41.7 % @ 60 · 70 · 80 · 90 µm · 두 곡선 교점 ≈66 µm) · crude Heckel P_y 실험 ≈236 · DEM ≈285–333 MPa (압력 = 누른 채 · 기공 = 뺀 뒤 / 미상 — 섞인 상태) [카드 산술].
> · 우리 쪽: 순수 SE DEM P_y 138 MPa · 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 같은 표에 놓지 않는다 (SE 없음 · 롤 · 다른 재료 — 랩 표준과 다른 문헌 값) · 가져올 것 = 기공 결과마다 **'연산자 · 누른 채 / 뺀 뒤 · 고체 보존 점검'** 세 칸 (카드 §8 단계 0).

> 2026-11-12 추가 — `brodu2015_multiple_contact_dem_dense_granular` (Brodu · Dijksman · Behringer, Phys. Rev. E 91, 032201, 2015 · 3D DEM (자체 코드 · Hertz + 같은 알 다른 접촉의 반무한 탄성 변위를 겹침에 더함 · γ 1 개) + 자체 하이드로겔 514 알 3D 접촉력 실측 · 배터리 소재 없음 · 이하 [Brodu15]) — **'접촉끼리 독립' 가정의 정량 반례 (탄성판) · 위 Gonzalez/Giannis 줄 (L744 · L757–L767) 의 Brodu 서술을 원문으로 대조.**  측정 E (23.3 kPa) 의 binary Hertz DEM = 최대 압축 (변형률 13.4 %) 판 힘의 **43 %** (Rtop 0.43 · 표 I [인쇄]) · 맞추지 않은 결합 모형 Gonzalez–Cuitiño 근사 ('Sphere to sphere') **0.70** · 반무한 탄성체 γ = 1 **0.80** · MC-DEM (γ ≈ 1.19 를 Rtop = 1 에 맞춤) **1.00** · errf 3.39 → 0.41 N (단위 = 그림 3 판독 RMS 재현으로 확정).
> · ⚠ 원문 대조: [Brodu15] 6 쪽에 Tatara · 단일 구 · '광탄성' · '반복' 낱말 0 건 → 위 L763–L766 의 *"세 정식화가 같은 실험(Tatara 1989 고무구)을 각자 복원"* 의 MC-strain 쪽은 Giannis 의 재구현 (γ 0.55) 이고, L744 · L761 의 *"O(C²)+반복"* 은 원문 *"O(ZN)"* (Z 알당 접촉 · N 알당 이웃) · 반복 서술 없음, L767 의 *"광탄성"* 은 원문에 없다 (측정법 = [8] Nat. Commun. 6, 6361 로 넘김).  고치지 않음 — 카드 문제로 보고 (`brodu2015_…` §13).
> · ★ L765 의 *"구분력은 다입자 · 다배치 예측에 있고 [Gonzalez 2012 는] 그 시험을 하지 않았다"* 의 빈칸을 [Brodu15] 가 채운다: **GC 근사식 ([14] 식 (3)) 을 다입자 자료로 시험 → Rtop 0.70 · errf 1.82 · errZ 0.34** (반무한 γ = 1 보다 Z 는 낫고 판 힘 · 분포는 못함).  단 침대 하나 · γ 를 같은 실험에 맞춤 → 독립 예측 시험은 Giannis 그림 14 뿐.  두 독립 구현 (Brodu · Giannis 그림 11a) 이 binary 0.43 ↔ 0.44 · γ = 1 0.80 ↔ 0.82 로 같다 [카드 산술].
> · 부호 (판정 없이): 측정 E 의 binary Hertz 가 이 **탄성** 조밀 침대에서는 **너무 무르다** (결합 항이 뻣뻣하게 고침) ↔ 우리 LPSCl DEM 은 측정 E 가 **너무 단단해** 18× 연화 — 빠진 물리가 다르고 방향이 반대 (Giannis §7-3 · Gonzalez §10.4 와 같은 결론).  식 (1) 은 E 와 무관 (원문 p.6) → 상대 보정 ∝ γ√(δ/R) [카드 산술] — 연화로 부푼 우리 겹침 (순수 SE ⟨δ⟩/d ≈ 11 %) 위에 얹을지, 실제 E 겹침 (≈ 1.6 % [카드 산술]) 으로 셀지가 결과 전 등록 칸.
> · ⚠ '13 %' 끼리 놓지 말 것: [Brodu15] 13.4 % = 침대 일축 변형률 (판 변위 ÷ 처음 높이 · 기준 ≈ 187 mm [카드 산술]) · 우리 11 % = 접촉 겹침 ÷ 지름.  랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 옆에 놓을 숫자 없음 (기공 보고 0).

> 2026-11-12 추가 — `lyu2026_two_layer_gradient_electrode_calendering_dem_fem` (Lyu · Dong · Guo, Int. J. Mech. Sci. 322, 111716, 2026 · PFC3D 3D DEM (단단한 구 · 항복 없는 비선형 Hertz–Mindlin · CBD 평행 결합) 평판 압연 + AM 구 → COMSOL 반쪽 전지 FEM · 액체 LIB 양극 (NCM + CBD 92 : 8) · SE 없음 · 이하 [Lyu26TL]) — **이중층 (층마다 입경이 다른) 침대의 층별 압력 축 한 벌과 '층 고체 보존 점검' 의 실례.**  처음 150 µm · 기공 48 % → 250 MPa 두께 C1 (큰 AM 한 층) 106.6 · C2 107.8 · C3 108.8 · C4 (작은 AM 한 층) 111.1 µm (Fig 3e [판독]) = 전체 기공 26.8–29.8 % [카드 산술] · 층 기공 C2 위 (작은) 48 → 29.0 · 아래 (큰) 48 → 27.3 % · 층 차 최대 100 MPa 11.6 %p → 250 MPa 1.7 %p (Fig 4a [판독]) · 두 단계 압연 (250 MPa → 뺌 → 새 층 → 두 번째 0–150 MPa) 위 48 → 41.6 · 아래 39.4 → 35.2 % (Fig 7b [판독]).
> · ⚠ **연산자 · 상태**: 압력 · 두께 · 층 기공의 정의와 누른 채 / 뺀 뒤가 미기재 — 층 고체 (75 µm × 0.52) ÷ (1 − ε_층) 의 합이 Fig 3e 두께와 ±1 % 안에서 맞아 '층 소속 입자 고체 ÷ 층 두께' 로 읽힌다 [카드 산술] · DEM 기공은 CBD 구를 고체로 센다 (CBD 안 기공 · 진밀도 분모 없음).
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 같은 표에 놓지 않는다 (SE 없음 · LIB · 랩 표준과 다른 문헌 값) · 가져올 것 = 층상 · 경사 침대의 층 연산자 칸 (층 경계 = 입자 소속인가 z 고정인가) + 층 고체 보존 점검 (카드 §8 단계 0 · 단계 5).

> 2026-11-13 추가 — `chouchane2019_innov_voxelization_multiphase_meshing` [Chouchane19] (Chouchane · Rucci · Franco, ACS Omega 4, 11141–11144, 2019 · MATLAB 메싱 도구 (INNOV) · 물리 계산 · 실험 없음 · 예시 = 액체 LIB NMC + CBD + 기공 · SE 없음) — **같은 구조의 기공이 '센 자리' 에 따라 흔들리는 크기의 한 예와, 입자 → 격자 단계 규칙이 빠진 넘김 원전.**
> · 값 [인쇄 p.2 · 표 1]: 이진 영상 기공 50.1 % ↔ 사면체 메시 49.7 % ↔ 매끄럽게 한 메시 50.07 % (매끄럽게 전 49.69 %) · 상별 부피 보존 (메시 ÷ 영상) void 99.2 · AM 101.6 · CBD 99.7 % · 합격선 '< 2 %' (근거 없음).
> · ⚠ **구 (CGMD 중심 · 반지름) → 이진 영상 규칙이 원문에 없다** (*"A specific function converts this input into binary images"* 한 문장 · 겹침 · 상 우선 · 화소 크기 µm 미기재) — 이진 영상은 같은 상 겹침을 한 번만 센다 (합집합 꼴 · ε_sphere 아님) [카드 해석].  benhadjali2026 (WIP ↔ CUP) L450 · benhadjali2025 L379 · benhadjali2026 완전결합 L404 가 이 논문을 '겹친 구 → 상 · 복셀 크기 규칙의 원전' 으로 기대했으나 원문에 없다 (카드 §0-1) — 그 사슬의 겹침 규칙 (CBD 부피 → AM / SE) 은 benhadjali2025 · benhadjali2026 한 방향 판의 본문에 있다.
> · 우리 쪽: ε_sphere ↔ ε_union ≈1.5 %p · MPM 관례 ↔ ε_sphere 1.251 %p [우리] 는 **겹침 부기 규약 차이**로 그들의 0.4 %p (같은 영상의 메싱 · 매끄럽게 차이) 와 부류가 다르다 — 같은 표에 놓지 않는다 · 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 옆에 놓을 숫자 없음 (SE 0 · 압력 0 · 기공 ≈50 % = 랩 표준과 다른 문헌 값).  가져올 것 = 넘김마다 보존 점검 둘 ((가) 입자 → 격자: 상별 표현 부피 ÷ 참 부피 + 겹침 규칙 — 우리 CL-25 원장 쪽 (나) 격자 → 메시 · 해: 상별 부피 + 기공 두 값 + 매끄럽게 전후 — 그들 쪽) 과 기공 보고의 '센 자리' 칸 (카드 §7-2 · §8 단계 0).

> 2026-11-12 추가 — `clemmer2024_bpm_elastic_grain_compaction_beyond_jamming` (Clemmer · Monti · Lechman, Soft Matter 20, 1702–1718, 2024 · 2024-08-30 정정판) — 입자 하나를 점 입자 ~5000 개 결합망 (BPM · LAMMPS BPM 패키지) 으로 푼 **선형 탄성** 단분산 구 1024 개를 등방 · 주기로 재밍 (P/E_eff 10⁻⁶) 에서 φ_MC → 1 (P/E_eff ~1) 까지 누르고, 마찰계수만 φ_c 에 맞춘 Hertz DEM 과 견줌.  ⛔ **무차원 · 재료 없음 · 탄성만 (소성 · 파괴 · 응집 · 탈압 없음) · 등방 · 단분산** → 절대값 전이 0 건.
> · **φ 연산자 (단계 0)**: DEM 의 φ_sphere (구 부피 합) 는 고압에서 1 을 넘는다 (원문 p.9) — [판독] 같은 압력 점에서 φ_sphere − φ_MC = 0.004 (P/E_eff 6×10⁻³) · 0.018 (2×10⁻²) · 0.044 (4×10⁻²) · 0.074 (6×10⁻²) · 0.146 (0.1 — φ_sphere 1.045 ↔ φ_MC 0.899 → 기공 −4.5 % vs ≈ 10 %).  φ_MC = 무작위 점 10⁷ (DEM 10⁶) 을 점 입자 (d/2 구) ∪ 입자 볼록 껍질에 대해 검사 · 넷째 자리.  우리 조밀 순수 SE DEM 의 음수 ε_sphere 와 같은 현상 — 단 그들은 탄성 (부피가 실제로 주는) 입자라 합집합이 맞고 우리는 비압축 소성 SE 라 ε_sphere 를 정당화한다 → **연산자 선택 이유 (부피 보존 ↔ 압축) 를 결과 전에 적는다** (카드 §7-2).
> · **탄성만의 압밀 곡선 (Fig. 6b · [판독])**: BPM 매끈 P/E_eff ≈ 1.2×10⁻² (φ_MC 0.70) · 2.5×10⁻² (0.75) · 4.7×10⁻² (0.80) · 8.2×10⁻² (0.85) · 0.14 (0.90) · 0.28 (0.95) · 같은 φ_MC 에서 P_BPM/P_DEM ≈ 1.1–1.2 (0.70) → 1.4–1.5 (0.90) → 1.6–1.8 (0.95) = 원문 "within about a factor of two" (DEM 이 더 무르다 · `cardenasbarrantes2022_…` 와 같은 부호).  [카드 산술] LPSCl 실제 탄성 (E 22.06 · ν 0.360 [우리 DFT]) → E_eff 12.67 GPa → 300 MPa = P/E_eff 0.024 → **φ_MC ≈ 0.74–0.75** (등방 · 단분산 · 탄성만) — 랩 표준 순수 SE 10–13 % (φ 0.87–0.90) 까지 남는 몫 = 소성 · 재배열 몫 · 이 곡선으로 랩 표준에 닿으려면 E 4–6 배 연화 (우리 DEM 18 배 (hooke/hysteresis · 일축) 와 같은 양 아님 — 명목 P/E_eff 는 우리 DEM 으로 옮겨지지 않는다).
> · 갈림점: 마찰 무관 · 재밍 멱법칙 이탈 · DEM 이탈이 **φ − φ_c ≈ 0.1** 에서 함께 (원문 p.9–10 · p.14) — 우리 순수 SE 압밀 (φ ≈ 0.87–0.90) 은 그 위 = 2 체 접촉 가정이 깨진 영역 (*"This threshold may therefore mark the end of the assumption that grain–grain interactions are two-body"*, p.13).
> 2026-11-16 추가 — `ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation` [Ebner13] (M. Ebner · F. Geldmacher · F. Marone · M. Stampanoni · V. Wood, Adv. Energy Mater. 3 (2013) 845–850 · 실험 + 영상 분석 · DEM · FEM · MPM 없음) — 액체 LIB NMC111 양극 16 개 (NMC : C65 : PVDF = 96:2:2 · 94:3:3 · 92:4:4 · 90:5:5 × 롤 0 · ≈300 · ≈600 · ≈2000 bar = 0–200 MPa 명목 · 선압 36.3 · 72.5 · 241.6 N/mm · '6 cycles' · 상온) 을 싱크로트론 CT (TOMCAT 28 keV · 복셀 0.37 µm) 로 찍은 **압연 뒤 (하중 뺀 뒤) · 에폭시 함침** 기공률 — 식 (1) ε = 1 − φ_NMC − φ_NMC·x/(100 − 2x)·(ρ_NMC/ρ_CB + ρ_NMC/ρ_PVDF) (ρ 4.7 · 2 · 1.78 g/cm³ · 탄소 · 바인더를 꽉 찬 고체로 더함 = 그 안의 나노 기공은 기공) · 숫자는 그림 3a 에만 [판독 ±0.002]: 96:2:2 **0.425 → 0.413 → 0.352 → 0.310** · 90:5:5 0.477 → 0.498 → 0.443 → 0.252 (2000/0 비 0.73 · 0.53 [카드 산술] — 본문의 *"factor of two"* 는 4–5 wt% 에서만).  ⛔ 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) · 우리 real_14 15.6 % 와 같은 표에 넣지 않는다 (SE 없음 · 롤 · 뺀 뒤 · 질량 환산 연산자) · 16 개는 서로 다른 시료 — 92:4:4 · 90:5:5 는 NMC 등가 두께 t·φ_NMC 가 압연 단계 사이 최대 1.6 배 [카드 산술 · 두께 = SI 그림 S6 판독] → 압연 4 점은 한 시료의 궤적이 아니다 · 이 96:2:2 네 점은 zhang2026 그림 4c 'Experiment' 와 세 점에서 판독 차 ≤ 0.001 (그쪽 원문이 출처를 가르지 않음) · 90:5:5 의 1 − φ_NMC (0.591 · 0.607 · 0.564 · 0.414 [카드 산술]) 는 같은 자료로 그린 `ge2022_xct_initial_structure_dem_calendering_nmc333` 의 CT 칸 (0.599 · 0.611 · 0.559 · 0.419) 과 차 ≤ 0.009 (300 bar 비단조까지 같음).

> 2026-11-16 추가 — `swinkels1983_hip_densification_plastic_yield_creep_mechanisms` [Swinkels83] (Swinkels · Wilkinson · Arzt · Ashby, Acta metall. 31 (11) 1829–1840, 1983 · 스캔본 · 실험 + 해석 모델 · 계산 없음 · 납 · 주석 (100–200 µm) · PMMA · 열간 27–150 °C · **등방** (실리콘 기름) 1.38–13.79 MPa · DOI 인쇄 없음) — **균질화 압밀 (후보 M0) 의 원형: 소성 항복 · 멱법칙 크리프 치밀화를 Arzt 1982 의 배위수 n_f(Δ) · 접촉 면적 A_c(Δ) 로 고친 식 (21)–(24)**.
> · **측정 상태 (단계 0)**: 밀도는 피스톤 변위로 **누른 채 연속** (식 1) · 그 곡선은 시험 끝 **침지 밀도 (뺀 뒤)** 에 맞춰 환산 (회복 0 가정 [카드 해석]) · '영시 · 30 s 밀도' = 압력을 올리는 약 30 s 의 결과 (고압에서는 크리프가 섞였다고 원문이 스스로 고침) · 재현성 ±2 % · 분모 = 재료 밀도 (납 1.14 × 10⁴ · 주석 7.3 × 10³ kg/m³) — 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 재료의 값.
> · **새 소성 모델의 닫힌 꼴** [카드 산술 · 원문 미인쇄]: p_eff = 4a²Δ₀p_e/(x²n_fΔ) ≥ 3σ_y + A_c = 3(Δ − 0.64)a²/Δ₀ → **p_e/σ_y = (9/4π)·n_f(D)·D·(D − 0.64)** (D 0.80 → 0.81 · 0.85 → 1.19 · 0.90 → 1.66) — Fig. 20 · 21 실선과 ln 0.01–0.03 안 [판독] · 30 s 밀도와 저압 ±0.02 · 고압 +0.16 ln (원문 *"systematically underestimated"*).  Heckel 좌표에서 직선이 아니다 (국소 기울기 0.70 → 1.14 · 옛 최종 단계 식 (7) = K₁ 3/2).
> · **우리 값 대입 (등방 · 단분산 · 가공 경화 없음 — 판정 아님)**: MPM σ_y 0.30 GPa → 300 MPa 에서 D 0.826 (기공 17.4 %) · 랩 표준 10–13 % ↔ σ_y 181–220 MPa · ⚠ **P_y ↔ σ_y 환산이 모델에 걸린다** — 우리 DEM P_y 138 MPa 가 P_y/3 = 46 · 새 모델 할선 99 · K₁ 3/2 207 MPa (4.5 배) → 단계 4 의 환산 규칙을 결과 전에 등록 (CLAUDE.md `SELF-160` 과 같은 경고).
> · 크리프: 치밀화 속도의 압력 지수 6.5 (100 °C · 납 · 주석) · 옛 크리프 모델은 약 두 자릿수 빠름 · 새 모델 (24) + (16) 은 칠캐스트 A · n 으로 속도 5 배 · 밀도 1 % (주석 한 시험) · 우리 DEM · MPM 은 속도 무관 — "유지 중 치밀화 미포함" 한정어의 다른 재료 근거.
> · ⚠ 이 논문에 **기전 지도는 없다** (후보 표 기대 ↔ 서론 인용 [8, 14]) · Figs 20–21 의 가로축 정규화 회귀값 (K₁ · K₂ · C_T) 미인쇄 → 표 3 값으로 그림이 재현 안 됨 (rms 0.08–0.09 ↔ 두 상수를 풀면 0.02 [판독]) — 대조선으로 쓸 때는 표 1 · 2 원 밀도에서 다시 계산 · 단위 시험 후보: 식 (7) · (8) 의 기공 하나 붕괴 압력 2σ_y ln(b/ρ) (구) · (2/√3)σ_y ln(b/ρ) (평면 변형 원통) [카드 산술].

> 2026-11-16 추가 — `ge2022_xct_initial_structure_dem_calendering_nmc333` [Ge22] (Ge · Cumming · Smith, Powder Technol. 403, 117366, 2022 · Altair EDEM 2021 · EEPA (n 1.5) + Potyondy–Cundall 결합 · 3D · 액체계 LIB NMC333 : C65 : PVDF = 90 : 5 : 5 · SE 없음) — **실측 CT 미압연 구조 (Ebner 2013 · 입자 5106 개 → 구) 를 출발 상태로 한 평판 압축 DEM** (판 0.01 m s⁻¹ · 0 · 300 · 600 · 2000 bar · 가압만 · 탈압 없음).
> · **공극 연산자 (단계 0)**: 겹친 구 = 점 세기 합집합 (Monte Carlo · 격자 · 식 29–30) — 원문 *"Due to the soft particle model used in DEM simulations, the AM particles undergo deformations during calendering, and overlaps between AM particles can occur. Therefore, the accurate calculation of porosity is non-trivial"* (p.4) · 겹치지 않는 구 시험 (Fig 4 · [판독 · 벡터]): 9.8 × 10⁵ 점 (격자 0.50 µm) 에서 격자 2.07 % ↔ Monte Carlo 0.027 % · 격자 0.81–0.40 µm 에서 1.85–2.07 % 로 평평 (줄여도 안 준다).
> · 값 [표 2 → 카드 산술 · Fig 7 판독]: AM 밖 부피 (공극 + CBD) DEM 0.628 · 0.601 · 0.570 · 0.417 ↔ Ebner CT 0.599 · 0.611 · 0.559 · 0.419 · CBD 를 조밀 고체로 뺀 ε_Pore 0.525 · 0.49 · 0.45 · 0.255 [인쇄] — ⚠ DEM = 판 압력 도달 구조 (누른 채로 읽힘 [카드 추론]) ↔ CT = 압연 뒤 (상태가 다른 두 칸) · φ_Par·h_c = 0 bar 27.9 µm ↔ 300–2000 bar 21.1–22.5 µm (두께 ↔ 공극 상자 어긋남 [카드 산술]).
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 문헌 값 (SE 없음 · 공극 = AM 밖 · 200 MPa 까지) — 판정 · 맞춤에 안 쓴다 · 가져올 것 = 공극의 정의 · 측정 상태 · 고체 보존 (φ·h) 세 칸을 결과 전에 등록하는 꼴 (위 [Song25CT] 와 같은 계보) · 판 속도 0.01 m s⁻¹ 는 우리 DEM 판 속도 (0.01 mm s⁻¹) 의 1000 배 [카드 산술] · 준정적 점검 원문 없음.

> 2026-11-16 추가 — `stershic2015_fabric_tensor_calendering_nmc_xct_dem` [Stershic15] (A.J. Stershic · S. Simunovic · J. Nanda, J. Power Sources 297 (2015) 540–550 · 공개 CT (Ebner 2013) 분석 + LIGGGHTS 헤르츠 구 DEM · 3D · 액체 LIB NMC111 : C65 : PVDF · SE 없음) — **같은 '2000 bar' 가 두 상태 · 두 연산자**: 표 3 NMC 부피 분율 CT (압연 뒤 · 에폭시 함침) 0.38 · 0.39 · 0.44 · 0.49 → 0.50 · 0.52 · 0.54 · 0.55 ↔ DEM (판 압력 도달 = 누른 채 · *"overlapping volumes subtracted so that the volume is counted only once"* = 합집합) 0.44 · 0.51 · 0.51 · 0.60 → 0.69 · 0.69 · 0.70 · 0.71 (90 · 92 · 94 · 96 wt% · 0 → 2000 bar) [인쇄 p.545].
> · 연산자 차 [카드 산술 · 두 카드]: 같은 ETHZ 자료를 [Ebner13] 식 1 로 거꾸로 낸 φ_NMC 0.409–0.521 (0 bar) · 0.586–0.625 (2000 bar) 보다 이 논문 CT 값이 0.03–0.04 · 0.05–0.09 낮다 (계산법 [미확인] · 워터셰드 수축 방향) · DEM 2000 bar 가 Φ_RCP 0.684–0.686 을 0.004–0.026 넘는 것 = 겹침 (원문) · 인쇄 Φ_RCP 다섯 값은 식 상수 0.637 이 아니라 0.634 로 재현 · '0 bar 차 0.06–0.11' 은 92 % 에서 0.12 [카드 산술].
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 문헌 값 (SE 없음 · NMC 상만) — 판정 · 맞춤에 안 쓴다 · 가져올 것 = 단계 0 등록 칸 넷 (압력 + 상태 (누른 채 / 뺀 뒤) + 부피 연산자 (구 부피 합 / 합집합 / 영상) + 배위수 정의) — [Ge22] · [Song25CT] 와 같은 계보 (DEM 누른 채 ↔ CT 뺀 뒤를 같은 압력 칸에 넣은 선례).

> 2026-11-16 추가 — `sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` [Sonzogni24] (Sonzogni · Vanson · Reynier · Martinet · Ioannidou · Radjai, Powder Technol. 442, 119891, 2024 · 자체 코드 Rockable · 3D 강체 구 24 425 개 + 결합재 껍질 R_p 0.34 µm 응집-소성 접촉 법칙 · **실제 크기 회전 롤 R_c 10 cm** · 마찰 구동 · x 주기 · 액체 LIB NMC811 : CB : PVDF = 96 : 2 : 2 · SE 없음) — **롤 압연 뒤 기공률 · 되돌아옴**.
> · 값 [판독 · 벡터 그림 5]: 간극 75 → 50 µm (C_r 13.8 → 42.5 %) 에서 기공률 34.2–34.6 → 23.0–23.5 % · 롤 최대 응력 43–45 → 126–130 MPa · 되돌아옴 C_r − C_f 2.2 → 3.7 %p = 1.9–3.2 µm (C_f = 0.951 C_r − 1.70 [카드 산술]) · 속도 (0.5–5 m/min) 무관 · 실험 9 점 (표 1 · 1–2 m/min) 두께 62–68 µm · 기공률 23.4–29.2 % · 되돌아옴 1.5–4 µm [인쇄 · 카드 산술] · 맞춤 식 ε = 0.17(0.57 + C_r)^−1.5 + 0.06 (잔류 0.15–0.16) · ε = 9.5(σ_max + 140)^−0.53 − 0.26 (212 MPa 위 비물리 — 저자).
> · ⚠ 맞춘 값 ζ (경화 지수) 를 단축 압축 · 탈압 시험의 실험 기공률 + 두께에 맞췄다 → 롤의 기공 · 두께 일치는 독립 검증 아님 · 오차 막대 = 한 런의 5 구역 · 그림 4 의 롤 통과 시간이 L_c/v 보다 ≈ 90–120 배 짧다 (시간 배율 미기재 [카드 산술]) · 그림 7 ↔ 그림 5c 속도 색 뒤바뀜.
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 문헌 값 (SE 없음 · 롤 ≤ 130 MPa · 지나간 뒤) — 판정 · 맞춤에 안 쓴다 · 가져올 것 = DEM 기공 = 껍질 포함 구 부피 합 (우리 ε_sphere 와 같은 규약 · 인쇄 식 (2) 는 '1 −' 빠짐) · 기공 정의역 (구역 40.6 % ↔ 전체 0.44) 과 오차 막대의 뜻을 결과 전에 적는 꼴.

> 2026-11-16 보강 — `lyu2025_3d_dem_drying_calendering_lib` [Lyu25] (Lyu · Dong · Gao · Guo, Int. J. Electr. Power Energy Syst. 165 (2025) 110521 · PFC3D 5.00 · 3D 구 DEM (탄성 접촉 + 선형 접촉 · 병렬 결합) · 유체 대리 건조 → 평판 압연 0.01 m/s · 액체 LIB 양극 'NCM' (화학식 미기재) + CBD · SE 없음 · 탈압 없음) — **검증 그림 3 = DEM 누른 채 ↔ 실험 압연 뒤**.
> · 값 [판독 · 원 래스터]: DEM 57.0 · 43.0 · 38.0 · 31.0 · 23.0 % ↔ 실험 [45] 52.2 · 41.6 · 37.2 · 29.5 · 21.7 % (≈0 · 20 · 43 · 79 · 159 MPa) — 실험 점 = 정본 sangros2019 표 1 (압연 뒤 측정) 과 같은 값 · DEM 은 판 하강만 · 차 +0.8 ~ +4.8 %p (0 MPa 가 가장 크다 = 출발 상태 차).
> · 자기 점검 두 개 [카드 산술]: (1 − P)·h = 34.4 → 31.3 µm (−9 % · 주기 단면이면 같아야 함 · 측정 영역 미기재) · 판 힘 ÷ 단면 121 MPa (집전체 140–142) ↔ 접촉 virial σ_zz 164 MPa (1.36 배 · V 미기재) — '압력' 이 어느 읽기인지 표에 없으면 같은 그림 안에서도 30 % 가 갈린다.
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 문헌 값 — 판정 · 맞춤에 안 쓴다 · 가져올 것 = 단계 0 등록 칸 (압력 읽기 (벽 반력 ↔ virial) · 상태 · 연산자 · 측정 영역 · (1 − ε)·h 점검) — [Ge22] · [Stershic15] 와 같은 계보 (DEM 누른 채 ↔ 실험 뺀 뒤) · 판 속도 0.01 m/s = 우리 DEM 의 1000 배.

> 2026-11-16 추가 — `puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups` [Puls24] (S. Puls · E. Nazmutdinova · F. Kalyk · … · W. G. Zeier · N. M. Vargas-Barbosa (교신 1 명), Nat. Energy 9 (2024) 1310–1320 · Analysis · 21 연구 그룹 실험실 간 연구 · 실험만 · DEM · 계산 없음) — **같은 분말 (MSE Li₆PS₅Cl D50 ≈1 µm) 의 순수 SE 분리막 · 펠릿이라도 셀 표의 '두께 · 질량' 은 밀도 측정이 아니다**:
> · 값 [카드 산술 · Source Data MOESM6 · SI 표 2–20]: 셀 분리막 겉보기 밀도 m/(A·l) **1.41–1.79 g cm⁻³** (27 셀 · 13 그룹 · 중앙 1.50) · 분리막이 받은 최대 압력 255–720 MPa 와 Spearman −0.30 (가장 높은 720 MPa 셀이 가장 낮은 1.41) · 1.64 로 나누면 1 을 넘는 그룹 넷 (F · H · K · N) · l_SE 200 µm (S) 는 3.8 g cm⁻³ (불가능) · 조정 그룹 펠릿 (250 mg · ⌀10 mm · 380 MPa 3 분 · 두께 2.02 · 2.19 mm [인쇄 SI 표 26]) = 1.573 · 1.458 g cm⁻³ → 저자 'theoretical' 1.87 기준 기공 15.9 · 22.1 % ↔ 1.64 기준 4.1 · 11.1 % · 두께를 잰 상태 (다이 안 · 밖 · 하중 중 · 뺀 뒤) [미확인].
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 문헌 값 — 판정 · 맞춤에 안 쓴다 · 가져올 것 = 단계 0 등록 칸 (두께를 잰 상태 · 방법 · 진밀도 분모 (1.64 / 1.87) 표지 · 압력 이력 (올림 · 내림 속도) — 원문 Table 1 이 보고 항목으로 권고 · 원문도 *"not monitored"*) · 셀 표의 두께로 순수 SE 기공을 만들지 않는다.

> 2026-11-17 추가 — `chung2008_dem_parameters_bulk_behaviour_confined_compression` [Chung08] (Y. C. Chung · J. Y. Ooi, Particulate Sci. Technol. 26 (2008) 83–96 · PFC3D 3D DEM · Hertz-Mindlin 탄성 무점착 + 같은 장치 구속 압축 실험 · 유리구슬 Ø10 mm 단분산 구 · 옥수수 겹친 구 4 개 · 아크릴 원통 Ø145 mm · ≤ ≈61 kPa · 싣기만) — **입자 강성을 낮추면 무엇이 바뀌나를 실험 대조로 가른 예: 벌크 강성 (압축 변위) 은 '직접', 벽 · 바닥 하중 전달은 '부차'.**  G₀ → 0.01G₀ → 0.0001G₀ 에서 790 N 판 변위 유리 7.27 → 10.25 → 36.83 mm · 950 N 옥수수 7.77 → 17.86 → 77.86 mm · 바닥 몫 유리 0.74 → 0.62 → 0.57 (무를수록 미끄럼 ↑ → 동원 벽 마찰 평균 0.077 → 0.150 → 0.212 ↔ 입력 0.24) · 옥수수 0.64 → 0.64 → 0.69 [판독 · 원 래스터 · `digitized.csv`] · 원문 *"the bulk stiffness in confined compression was directly influenced by the particle stiffness"* (p.91) · *"Reducing the particle stiffness by a few orders only has secondary effects on the load transmission in the quasi-static assembly, while providing a huge computational advantage"* (p.95).
> · 우리 쪽: 18 배 연화 (E 24 → 1.35 GPa) 가 맞추는 양 (300 MPa 기공 · 두께) = 이 논문이 '직접 바뀐다' 고 한 쪽 ⇒ 연화는 계산 편의가 아니라 **벌크 보정 손잡이** (frame [2]) — 이 논문을 '연화해도 결과 불변' 의 근거로 인용하지 않는다 [카드 해석] · σ/E: 우리 DEM 0.22 ↔ 이 논문 옥수수 0.0001G₀ 0.36 (같은 자릿수 · 그 런에서도 바닥 몫 0.64 → 0.69) [카드 산술 · 같은 양 아님].
> · ⚠ 연산자: 기공 · 밀도 · 배위수 값 0 (원문) · 초기 기공 어림 유리 38.5 % · 옥수수 32.9 % [카드 산술 · 가정 셋] · 그림 8 변위 영점 [미확인] · 강성 연구의 유리 생성 = 원문 미기재 (그림 9a G₀ 가 그림 3b 1.01d 곡선과 ±3 N 안 [판독 대조]).
> · ⛔ 값 전이 금지 (유리 · 옥수수 · mm · kPa · 탄성) — 랩 표준 (순수 SE 300 MPa 10–13 % · 1.64 g/cm³) 과 같은 축이 아니다.

> 2026-11-17 추가 — `berkenkemper2023_compressibility_descriptors_binary_mixtures_deformation` [Berk23] (S. Berkenkemper · S. Klinken · P. Kleinebudde, Powder Technol. 424 (2023) 118571 · 약학 부형제 넷 (소성 MCC · HPC · 취성 유당 TA · 무수 인산수소칼슘 DCP) · 세 이원 혼합 (소성–소성 · 소성–취성 · 취성–취성) 0–100 % (w/w) · 압축 시뮬레이터 Ø8 mm 300 MPa 한 번 · in-die 압축 분석 + 뺀 뒤 정제 · 계산 없음) — **변형 거동이 다른 두 분말을 섞으면 기공 · Heckel Py 는 선형 혼합 규칙 아래로 (더 압축되는 쪽이 30 % (w/w) 부터 지배), Johanson K · Walker W · Kawakita ab 는 거의 선형.**  뺀 뒤 기공: 소성–소성 MCC_HPC 1.06 → 6.88 % 거의 선형 (최대 차 = 끝점 차의 0.13) · 소성–취성 MCC_DCP · 취성–취성 TA_DCP 는 순수 DCP 23.8 % 에서 볼록하게 선 아래 (최대 −6.4 · −7.3 %p = 끝점 차의 0.38 · 0.46 (무게) · 0.25 · 0.30 (부피)) · Py 도 같은 꼴 (0.37 · 0.45 / 0.24 · 0.30) · ab 는 세 혼합 ≤ 0.11 [판독 · 카드 산술 — 원문은 선형을 눈으로 판정 · 통계 없음] · 원문 *"This again argues for Jetzer's [32] approach rather than the formed skeleton theory of less deformable material"* (p.9).
> · 가압 중 ↔ 뺀 뒤 (같은 정제): 순물질 ≈297 MPa 가압 중 DCP 20.7 · TA 3.1 · MCC 1.0 · HPC −6.7 % (음수 = 고체 분율 > 1) ↔ 뺀 뒤 23.8 · 7.8 · 6.9 · 1.1 % [판독 그림 1 · 4–6 · 카드 산술] · 원문 *"a porosity decrease up to negative porosity values is reversible elastic deformation of the material under pressure [72]"* (p.8) · in-die 탄성 회복 ER 2.5 (DCP) – 8.9 % (HPC).
> · 우리 쪽: 복합 (AM + SE) 기공을 순물질 기공의 선형 보간으로 예측하지 않는다 (변형 거동이 크게 다르면 끝점 차의 수십 % 벗어남 · 분율은 부피로 — NCM/LPSCl 밀도비 ≈2.9 [카드 산술]) · 순수 SE 기공을 랩 표준 (10–13 % · 1.64 g/cm³) 옆에 놓을 때 '가압 중 / 뺀 뒤' 표지 · DEM 순수 SE 의 ε_sphere 음수는 실험에서도 (다른 원인 — 진밀도 분모 · 가역 탄성) 나오는 꼴 → 경고 칸으로 [카드 해석] · Heckel Py: 최대 압력이 Py 근처면 재료 값이 아니다 (DCP ≈470 MPa @300 MPa · 원문 p.9) → 300 MPa 까지의 순수 LPSCl Heckel (`lee2025_heckel_argyrodite_powder_densification_nanoindentation` in-die 294–344 MPa [다른 카드]) 에 같은 경고.
> · ⛔ 값 전이 금지 (약학 분말 · 300 MPa 한 압력 · x50 62–124 µm · '취성' DCP = 깨지는 응집체) — 랩 표준과 같은 축이 아니다 · Jetzer '무른 쪽 지배' 결론을 단단한 탄성 AM 이 다수인 우리 계에 그대로 옮기지 않는다 (Bouvard 골격 쪽이 살아 있을 수 있다 [카드 추론]).

> 2026-11-18 보강 (SI 반입) — `schneider2023_particle_size_pressure_transport` [Schn23] (C. Schneider · … · B. V. Lotsch, Adv. Energy Mater. 13 (2023) 2203873 · SI 46 쪽 · 실험 (CompreCell Ø6 mm · 50 mg · 0.01–1.7 GPa) + 강체 구 DEM + 복셀 FV + AIMD · LGPS 형 t-Li₇SiPS₈ **단일상** 펠릿 · 체 분율 둘 (부피 D50 35 · 138 µm)) — **같은 장치에서 '누른 채 (in die)' 와 '누른 뒤 10 MPa (out of die)' 상대밀도를 잰 황화물 SE Heckel (SI 그림 S9d) + DEM 이 그 두께를 실험에서 받는 설계.**
> · 값 [판독 · `figures/…/si_digitized.csv` · 분모 = 비중병 2.008 g/cm³]: 1.7 GPa 96.5 → 92.8 % (<50 µm) · 91.7 → 89.0 % (>50 µm) = 회복 3.7 · 2.7 %p · 0.3 GPa 81.5 · 79.5 % (in / out 이 마커 크기 안) · in die P_y = 1/K 는 맞춤 구간 0.5–1.0 / 0.6–1.4 / 1.0–1.7 GPa 에 0.80 / 0.94 / 0.97 GPa (<50 µm) [판독 산술] (본문 0.95(3)).
> · DEM (SI 표 S5 · 식 S8 – S14): 선형 스프링–대시포트 + Coulomb · 소성 · 점착 없음 · k_N 0.01 N/m (*"we are not interested in the resulting global reaction force"*) · μ 1.0 (*"middle of the range"*) · c_COR 0.1 · 압력 = 두께에 대응시킨 이름 (*"For each pressure level p_i corresponding to a certain pellet thickness"*, p.S-29) ⇒ 그들 DEM 은 압밀을 예측하지 않는다 [카드 해석] · 9591 구의 면적 질량은 실험과 0.7 % 안 [카드 산술].
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 문헌 값 — 판정 · 맞춤에 안 쓴다 · 가져올 것 = ① 가압 중 / 뺀 뒤 (뺀 뒤 적층압 값과 함께) 표지 ② P_y 는 맞춤 구간과 함께 ③ 진밀도 분모 표지 (비중병 2.008 ↔ 결정학 1.923 = 4.4 % → 95 % 가 99 %) ④ '두께를 받는 DEM' ↔ '압력에서 기공을 내는 DEM (우리)' 구분 — 그들의 DEM/FV 일치를 압밀 검증으로 인용하지 않는다.
> · ⛔ 값 전이 금지 (t-Li₇SiPS₈ · 수십 µm 체 분율 · GPa 영역) · 우리 300 MPa 근처의 회복 크기는 이 그림으로 못 가른다 (두 값이 겹친다).

> 2026-11-22 추가 — `park2022_am_shape_size_pressure_tortuosity_electron_blocking_al2o3` [Park22] (S.-Y. Park · J. Jeong · H.-C. Shin, Appl. Sci. 12 (2022) 12692 · 실험 · 계산 없음) — **단단한 비활성 가상 AM (Al₂O₃) 68 vol% + LPSCl 3 µm + 카본블랙 펠릿 (ε_SE 0.32) 의 성형압별 기공**: 44 · 109 · 327 · 545 · 655 MPa 에서 구 20.4 · 20.0 · 16.4 · ≈15 · 15.4 % · 판 23.5 · 19.5 · 18.1 · 15.0 · 15.3 % · 섬유 50.6 · 43.6 · 32.1 · 29.5 · 29.3 % [판독 그림 9b · 327 · 545 MPa 는 가로축 판독] — 겉보기 Heckel P_y ≈1.9 · 1.5 · 1.1 GPa [카드 산술] (단단한 골격이 하중을 지는 복합의 느린 치밀화 · 순수 SE 항복이 아님) · 섬유 응집체 미세 기공은 SE 의 *"limited electrolyte ductility"* 로 고압에서 29 % 에 멈춘다 (p.14).
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 문헌 값 — 판정 · 맞춤에 안 쓴다 (기공 = 1 − V_theo/V_real · 이론 밀도 · 카본블랙 양 미인쇄 · 측정 때 압력 상태 미기재) · 가져올 것 = R1 (단단한 골격 68 vol% 은 655 MPa 에서도 15 % 근처) · R6 (소성 SE 도 응집 미세 기공은 못 채운다 → MPM 이 과하게 채우는지 견줄 정성 표적).

> 2026-11-22 추가 — `kim2024_r2r_dry_10mah_nca_cathode_ptfe_two_step_calendering` [Kim24R2R] (J. Kim · K. Park · … · T. Song · U. Paik, Adv. Energy Mater. 14 (2024) 2303455 · 실험 · 계산 없음 · 액체 LIB 건식 PTFE NCA 양극 · NCA 쌍봉 96 : CB (+ 그래핀) 1.8 : PTFE 2.2 wt% · 고체전해질 없음) — **AM 지배 건식 막의 압밀 선도 (SI · Carver 프레스 · 2 차 압력 0.8–770 MPa · 압밀 밀도 = 전극 밀도 / 세 성분 이론 밀도 합 4.5 g/cc · '2 차 압력을 가한 뒤' 측정)**: 1 차 90 MPa 막 (HM) 71.6 % 평탄 (≈40 MPa 까지) → 85.3 % (≈760 MPa) · 1 차 140 MPa 막 (IM · NCA 파쇄) 74.4 → 86.1 % [판독 그림 4c] · 300 MPa 보간 HM 79.6 · IM 81.2 % (빈 곳 20.4 · 18.8 %) · 80 % (= 3.6 g/cc 최종 전극) 도달 ≈323 · ≈236 MPa · 단계 3 기울기 12.8 · 11.3 %/decade (D–log P · R² ≥ 0.997) · 겉보기 Heckel P_y ≈1.13 · 1.33 GPa (R² 0.97 · 잔차 활꼴) [카드 산술]
> · ★ 압력 이력: 같은 2 차 압력에서 1 차 압력에 따라 2.9 → 0.8 %p 차 (압력이 오를수록 줄어듦) · HM 은 1 차 압력 근처까지 거의 안 치밀해짐 (+0.97 %p @77 MPa · '압력 기억' [카드 추론]) · IM 은 19 MPa 부터 치밀해짐 ('동적 재배열' = 저자 해석: 충돌 · 파쇄)
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 다른 문헌 값 — 판정 · 맞춤에 안 쓴다 · AM 96 wt% 침대가 300 MPa 에서 빈 곳 ≈20 % = '소성 흐름 없는 단단한 골격 바닥 ≈20 %' 표현과 자릿수만 같다 (PTFE · CB 변형 · 파쇄 · 2 단 이력 · Carver · 뺀 뒤 포함 — 단단한 구 실험 아님) · 겉보기 P_y GPa 급 = [Park22] (Al₂O₃ 68 vol% + LPSCl · ≈1.1–1.9 GPa) 와 같은 자릿수 → AM 많은 복합에 순수 SE P_y (138 MPa) 하나를 쓰지 않는다 · 가져올 것 = 단계 0 등록 칸 (분모 = 성분 이론 밀도 합 · 압력 이력 · 측정 상태)
> · ⛔ 압력 목록 · 다이 · 유지 · 시료 수 · 오차 · '압밀 상수' 값 미인쇄 · 90 / 140 MPa 가 롤 압력인지 프레스로 흉내 낸 것인지 [미확인] · 값 전이 금지 (액체 LIB · NCA · PTFE).

> 2026-11-23 추가 — `cho2026_pore_network_homogeneity_powder_compacted_se_separator` [Cho26PN] (H.-R. Cho · H.-J. Kim · … · S.-K. Jung, ChemRxiv 10.26434/chemrxiv.15009882/v2 (2026-10-08 게시) · **동료 심사 전 원고** · 실험 + 이미지 기반 선형 탄성 FEM · DEM · MPM 없음) — **상용 argyrodite 분말 셋의 순수 SE 펠릿 기공 (3 PSD × 110 · 220 · 330 · 440 MPa · 표 S1 · 펠릿 5 개 평균 ± SD)**.  ⛔ 측정 상태 = **누른 뒤 · 다이 안 (꺼내지 않음) · 하중은 뺀 뒤 (그림 S2 사진 · 프레스 밖)** · 분모 = Li₆PS₅Cl 진밀도 **1.64 g/cm³** (출처 인용 없음 · 분말 조성 · 실제 밀도 미측정) · 200 mg · ⌀13 mm PEEK · 2 분 유지 · 두께는 범위 0.9–1.3 mm 만 인쇄 · 가압 중 · 꺼낸 뒤 값 없음.
> · 값 [인쇄 표 S1]: 넓은 PSD (BD · D50 ≈9.9 µm [판독]) 13.78 / 7.88 / 4.94 / 1.73 % · SE-2 21.84 / 13.84 / 8.04 / 3.69 % · 좁은 PSD (ND · D50 ≈1.6 µm [판독]) 23.75 / 15.82 / 9.28 / 6.19 % (110 / 220 / 330 / 440 MPa) — 같은 분모 · 같은 상태에서 **PSD 만으로 기공이 2–4 배** (440 MPa 3.6 배).  300 MPa 보간 [카드 산술] ND ≈10.7–11.1 · SE-2 ≈9.3–9.6 · BD ≈5.6–5.7 % · Heckel (원문은 안 함 · 누른 뒤 밀도) P_y ≈164 · 187 · 241 MPa (R² 0.964–0.997).
> · ★ 평균 ≠ 국소: 440 MPa BD 펠릿 1.73 % ↔ FIB-SEM 국소 8.129 % (공간 SD ≈4.4 %p [판독]) · ND 6.19 ↔ 6.752 % (≈1.6 %p) — 저자 *"these local values should not be interpreted as direct substitutes for pellet-averaged porosity"* (p.7) · 국소 Er (나노압입 지도 110 점) 의 HI = IQR/중앙값 BD 0.74 → 0.24 ↔ ND 0.16 → 0.04 (110 → 440 MPa [판독]).
> · 우리 쪽: 랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 과 **같은 분모 · 같은 상태 이름의 다른 문헌 값** — 판정 · 맞춤에 안 쓴다 · 가져올 것 = ① 단계 0 등록 칸에 **분말 PSD (D10 · D50 · D90)** 를 더한다 (같은 압력에서 PSD 만으로 2–4 배) ② 단계 4 결과 전 대조 (PSD 꼬리표 · '누른 뒤 다이 안' 꼬리표) ③ 공극망 균일성 지표 (z 투영 국소 기공 지도 SD · Moran's I · 공통 백분위 문턱) 를 DEM · MPM 침대 출력에 — ε 하나로는 BD 가 '가장 치밀' 인데 국소로는 가장 고르지 않다 · BD 1.73 % 는 단단한 구 바닥 (~20 %) 아래 = 소성 흐름 쪽 증거 (frame [1] · [2]).
> · ⛔ 원고 · 심사 전 · 지도는 조건마다 펠릿 하나 · BD ↔ ND 는 D50 · PSD 폭 · 기공이 함께 바뀐 비교 · 같은 D50 · 같은 기공 3D 비교 (그림 5) 는 판독 관찰 (5a 좁은 PSD 곡선 없음 · 5d ≈ 그림 S6) 로 입력 [미확인] — 숫자 인용 보류.

> 2026-12-06 추가 — `wang2026_sodium_gradient_electrode_dem_biobjective_optimization` [Wang26Grad] (Y. Wang · R. Xu · … · P. Liu · Q. Zheng, J. Energy Chem. (2026 · Journal Pre-proof) · DOI 10.1016/j.jechem.2026.11.034 · DEM 중력 침강 · 압축 → 3D 입자 분해 FEM (COMSOL) + GPR · NSGA-II · 실험 = NVPF · Na 반쪽 전지 · 12-06 Claude API 묶음) — **DEM 으로 쌓은 경사 전극 — 쌓기 절차의 뼈대만 있고 DEM 접촉 매개변수는 0 개**
> · 원문 [인쇄 본문 p.8]: 생성 평면에 무작위로 하나씩 삽입 (초기 속도 0) → 중력 침강 (g = 9.81 m s⁻²) → 모든 입자 v_p < 10⁻⁵ m s⁻¹ 에서 정지 → 쌓인 직후 기공 0.45–0.50 → 압축 목표 기공 0.30–0.45 · 단분산 매끈한 강체 구 · 비선형 Hertz–Mindlin · 탄성률 · 마찰 · 시간 간격 · 엔진 · RVE · 압축 압력 [미확인].
> · 실험이 만든 경사 = 두 층 모두 1.5 µm 의 기공 경사 (SEP 쪽 33 µm ε 0.56 / CC 쪽 27 µm ε 0.46 · 12 mg cm⁻²) — 5 C 106.8 ↔ 균일 대조 69.7 · 64.9 mAh g⁻¹ [인쇄 p.18] · 입자 크기 경사 · GPR + NSGA-II 파레토 · 손상 해석은 시뮬레이션만.
> · 우리 쪽: LIGGGHTS 압축 침대 · 층상 침대 · 층상 복합 양극 계획의 절차 대조용 — 층상은 '아래층 침강 · 압축 → 윗층 삽입 · 침강 → 낮은 목표로 2 차 압축' 순서를 따르고 압력 · 판 변위 · 기공 정의를 같이 기록한다 (카드 §12) · Na 이온 · 액체 전해질 → 값 전이 0.
> · ⛔ Journal Pre-proof · 본문 · SI · 표 사이 숫자 불일치 다수 (카드 §14 — 압축 목표 0.30–0.45 ↔ 다룬 기공 0.46 · 0.56 · 증가율 분모 혼용 · 검증 전극 라벨 등).

> 2026-12-08 추가 — `patra2026_imaging_segmentation_reconstruction_transport_review` [Patra26] (P. A. Patra · S. R. Sethi · S. Ganguly, *Phys. Chem. Chem. Phys.* Accepted Manuscript 2026-12-04 · DOI 10.1039/D6CP01084A · 리뷰 + 자체 SEM 임계값 비교 1 건) — **SEM 분할 기공률의 규약 퍼짐이 우리 모형 간 차이보다 한 자릿수 크다**
> · 원문 [Table 4 · p.23 · 자체]: NiO / 탄소 / 니켈 폼 층상 전극 SEM 한 장 · MATLAB 임계값 16 종 → 기공률 5.79 % (Triangle) – 57.48 % (Minimum) · 원문은 RenyiEntropy · MaxEntropy · Yen · Triangle 을 (기준 없이) 빼고 *"40.8 to 57.13"* · Otsu 44.3 % = *"best estimate"* (p.22) — 실측 기공률 대조 없음 · 영상 메타 (윗면/단면 · 화소 크기 · 전처리) 없음.
> · 우리 산술 [카드 §3-1]: 16 점이 기공률 = −0.10 + 0.3916·T (R² 0.99989 · 100/256 = 0.3906) — 히스토그램이 평평해 **임계값이 곧 기공률** · 12 방법 퍼짐 16.6 %p (표준편차 6.1 %p) · 원인 (전처리 등) [미확인].
> · 우리 쪽: 관례 오프셋 MPM union 부기 ↔ ε_sphere = 1.251 %p (real_14 · 메인 리포 CLAUDE.md 2026-08-12 정정) · real_14 실험 앵커 15.6 % — 통제 없는 SEM 분할 기공률로는 이 크기를 가를 수 없다 → 실험 앵커 1 순위 = 같은 시료의 질량 · 두께 · 면적 기공률 · SEM 분할은 영상 종류 (단면) · 화소 크기 · 방법 · T · 경계 화소 규약 · 히스토그램 (쌍봉 여부) 을 함께 기록할 때만 2 순위 · DEM/MPM 단면과 SEM 단면은 같은 분할 규칙으로 이진화해 견준다.
> · ⛔ NiO / 니켈 폼 · 2D 한 장 — 기공률 값 전이 0 · 옮기는 것은 퍼짐의 크기와 기록 규약뿐.

> 2026-12-18 추가 — `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` [Gao27Strain] (X. Gao · S. Chen · L. Hong · X. Zhang, *J. Energy Storage* 187 (2027) 125563 · DOI 10.1016/j.est.2026.125563) — **⚠ 문헌 DFT 값 (단결정 벌크 주기 셀 · 0 K 정적 / 1000 K AIMD) · DEM 입력이 아니다.**
> · 원문 [`Table 2` · `Table S4`]: 무질서 Li₆PS₅Cl 208 원자 · 구속 일축 인장 (두 격자 벡터 고정) 구간 강성 K 0–2 % 26.41–29.53 GPa (U) → 2–4 % 11.88–18.46 GPa · 기준 셀 평균 인장 선응력 1.19 GPa · 인장만 (정적 압축 0) · 영률 아님 (저자 축자).
> · 원문 [`Table S40` · `Table S36`]: 1000 K 이중축 −2 % (압축) 세 방향 Dtr 효과 모두 미해상 (−17.62 · −8.68 · −12.16 % · 구간이 0 포함) · 큰 압축 ab −10 % 2.922 · ac −10 % 2.461 ×10⁻⁵ cm²/s (bulk 6.383) · 저자: *'distinct from a cell-level stack-pressure condition'* (p5) · ±20 % 는 *'beyond typical operating elastic strains'* (p8).
> · 카드 산술 [카드 §11-1]: 300 MPa / K 0–2 % → 구속 일축 ≈0.85–1.14 % · 300 MPa / 우리 comp1 B₀ 26.233 → 부피 −1.14 % (선형 ≈0.4 %) ⇒ 이 논문 ±2 % 이중축 (부피 ∓4 % ≈1.0–1.1 GPa 정수압 상당) 보다 작고 ±10 · ±20 % 와 자릿수 차. 우리 D0 연화 전 E (1.35 × 18 = 24.3 GPa) 와 K 는 같은 자릿수일 뿐 같은 양 아님.
> · 우리 쪽: 단계 7 (수송) 결과 전 대조 항목 1 — '압밀 펠릿 벌크 σ 를 압력 무관으로 둔다' 는 가정이 이 논문 소변형 압축 결과 (미해상) 와 모순 없음 (Korjus 2025 · wang2024 와 같은 방향) · 단 1000 K · 궤적 하나 · 미해상 ≠ 0.
> · ⛔ 입자 · 접촉 · 기공 · 소성 · 탈압 0 — 압밀 곡선 · E_eff · P_y · MPM E/σ_y 와 견주지 않는다 · 접촉 목 국소 응력 분포는 이 논문에 없다.

> 2026-12-18 추가 — `saravanan2026_vit_sem_hard_carbon_na_anode_dem_slurry_calendering` [Sara26HC] (S. Saravanan · P. T. Bhutia · I. Sierra Cardenas · M. Moreaud · A. A. Franco, ChemRxiv 2026-12-10 · DOI 10.26434/chemrxiv.15013702/v1 · 프리프린트 · 동료 심사 전 · SI 없음) — **형상 · 마찰이 압연 기공을 크게 바꾸지만, 보정이 압축 한계를 벌점으로 박아 압력축 정보는 지웠다**
> · 원문 [`Table 3` · PDF p32]: 하드카본 Na 이온 음극 · 강체 다구 DEM (0.25 µm 구) · 압연 기공 실측 ↔ 모의 35 % SC 0.519 ↔ 0.515 (보정) · 40 % SC 0.511 ↔ 0.522 (검증 1 점 · +1.1 %p) — 결론 *"within 1%"* 는 보정 점만 맞다.
> · 원문 [`Fig. 11(b)` 판독]: 같은 공정 · 같은 건조 µ 에서 실제 형상 ≈0.44–0.55 ↔ 부피 등가 구 ≈0.32–0.46 → 형상 차이 ≈8.5 (µ 1) – 12 %p (µ 0) · µ 0.2–0.25 위로 완만 [인쇄 p32 · p34].
> · 원문 [PDF p8 · p20]: 보정 비용 = 35 % SC 기공 오차 + 150 → 250 MPa 사이 기공 1 % 감소마다 10 % 벌점 (강체 HC 를 250 MPa 에서 '포화' 로 강제) · 실험 압연 = 두께 30 % 감소 (변위 제어) ↔ 모의 = 250 MPa 압력 서보 — 대응 근거 [미확인] · 탈압 = 힘 0 까지 · 수렴 · 롤 1 µm 위 · 되돌아옴 숫자 없음 (Video S3 · SI 없음).
> · 우리 쪽: 단계 5 (형상 표현이 압밀 하한을 정한다는 외부 정성 근거) · 단계 0 (보정 / 검증 분리 · 하중 조건 칸 — 변위 ↔ 압력 혼동을 등록 카드에서 막는다) · 단계 6 (탈압 출력에 두께 · 기공 회복을 따로 낼 이유) · 건조 단계 힘 축척 (E · 표면 에너지 · 압력 ÷ k 94.75) 은 우리 연화 규약과 같은 꼴의 '되돌림 규약' 대조용.
> · ⛔ 하드카본 · 수계 슬러리 · 액체 전해질 · 강체 (소성 0) · 프리프린트 · 검증 1 점 — 기공 · 점도 · 로딩 값 전이 0 · 옮기는 것은 절차 · 함정 (벌점이 압력축을 지움 · 변위 ↔ 압력) 뿐.

> 2026-12-18 추가 — `guan2026_lips_ternary_dpgen_calypso_csp_superionic` [Guan26LiPS] (C. Guan · Y. Fu · Z. Yu · R. Cai · H. Zhu · X. Zeng, *Chem. Sci.* 2026 (Edge Article · 권 · 쪽 없음) · DOI 10.1039/d6sc07094a · DP-GEN · CALYPSO 결정 구조 탐색 + DFT + AIMD · 실험 0) — **⚠ 문헌 DFT 값 (가상 상 단결정 0 K) · DEM 입력이 아니다.**
> · 원문 [`Table 1` · p.7–8]: 가상 Li–P–S 삼원 상 탄성 — 본문이 E 를 적은 세 상 Li₇P₁S₆ 84.4 · Li₁₆P₂S₅ 65.4 · Li₅P₁S₄ 42.4 GPa (기준 Li₇P₃S₁₁ 21.9 · β-Li₃PS₄ 29.5 GPa = [Deng16] 값 · 맞음) · B/G 0.79–2.61 · 탄성 계산법 (변형 크기 · 이온 이완 · 함수) 미기재.
> · 원문 [p.8]: *'Pugh 비가 대부분 1.75 를 넘어 소성 변형이 뛰어나다'* — B/G 있는 10 상 중 5 상만 넘는다 · 소성 · 항복 · 경도 · 입자 · 압축 계산 0 · Pugh 문턱 출처 ref 32 는 BiFeO₃ 탄성 논문 [카드 §10-6].
> · 카드 산술 [카드 §3-5]: 등방 가정 G · B · ν — Li₅P₁S₄ (B/G 0.79) 는 ν ≈ 0.055 · Pugh 1.75 ↔ ν ≈ 0.26.
> · 우리 쪽: 단계 0 (문헌 탄성 입력 등록) 의 결과 전 대조 항목 — 문헌 E · B/G 를 DEM · MPM 입력 옆에 놓기 전에 계산법이 적혀 있는지 본다 · 우리 탄성 입력은 정본 원장 위치만.
> · ⛔ 가상 상 · 단결정 · 0 K · 계산법 미기재 — 압밀 곡선 · E_eff · P_y · MPM E/σ_y 와 견주지 않는다 · Pugh 비를 소성 · 항복 근거로 옮기지 않는다.

> 2026-12-18 추가 — `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` [Schu26CIP] (L. Schuster · J. Hubl (공동 1저자) · … · J. K. Eckhardt · J. Janek, ChemRxiv 2026-12-10 · DOI 10.26434/chemrxiv.15013741/v1 · 프리프린트 · 동료 심사 전 · SI 미업로드) — **순수 LPSCl 등방 가압 (CIP 130–400 MPa · 45 분) 기공 5 점 — 뺀 뒤 · 기하 밀도 · 분모 1.87 (XRD)**
> · 원문 [`Fig 3b` 판독 · 끝점 인쇄 p.10]: ρ_rel 73.5 · 76.5 · 79.4 · 82.6 · 85.1 % (≈133 · 200 · 267 · 333 · 400 MPa) → 기공 26.5 → 14.9 % · 분모 = XRD 결정밀도 1.87 g/cm³ (S14 · 원문 p.31 *"Geometrical density underestimates the SE density"*).
> · 원문 [p.10–11]: 연결 기공 분율 90 → 55 % (130 → 400 MPa · 그림 3g 판독 ≈0.59) · 중앙 기공 0.5 → 0.1 µm · SEM 2D → SliceGAN 생성 3D · 25 → 50 nm 복셀에서 연결성 크게 감소 (해상도 의존 · 저자).
> · 카드 산술: 300 MPa 보간 기공 19.0 % (1.87) · 같은 겉보기 밀도 ÷1.64 = ≈7.6 % · Heckel 꼴 P_y ≈459 MPa (등방 · 뺀 뒤 · 5 점).
> · 우리 쪽: 단계 0 (기공 등록 카드에 분모 · 측정법 · 상태 칸 — 분모만 바꿔도 19.0 ↔ 7.6 %) · 단계 4 의 맞춤 표적 아님 (랩 표준 300 MPa 10–13 % · 1.64 고정 — 판정 없이 옆에만) · 연결 기공 분율을 압밀 구조 출력 관측량 후보로.
> · ⛔ 등방 (습식 백) · 뺀 뒤 · 연마 뒤 · 기하 밀도 (과소평가) · 분모 1.87 · d50 5 µm — 우리 일축 · 가압 중 · DEM P_y 138 MPa 와 같은 양 아님 · 일축 비교 (S7) 는 SI 라 미확인.

> 2026-12-24 추가 — `liu2025_undecanethiol_surface_lubrication_densification_lpscl_pellet_porosity` [Liu25UDSH] (M. Liu · E. Lu · … · J. Luo · P. Liu, *ACS Energy Lett.* 10, 1389–1396 (2025) · DOI 10.1021/acsenergylett.4c03387 · 실험만) — **순수 Li₆PS₅Cl 일축 압밀 기공 6 점 (94–375 MPa) 과 같은 가루의 전단 시험 — 단 기공의 분모 · 누른 채인지 뺀 뒤인지가 원문에 없어 CL-94 후보로만**
> · 원문 [`Fig. 2e` 판독 · 10.9 % 는 인쇄 p.1392]: 기공 17.9 · 16.9 · 15.5 · 12.9 · 12.2 · 10.95 % (94 · 148 · 188 · 266 · 281 · 375 MPa · NEI D50 5 µm · ⌀13 mm PEEK · 실온) · 진밀도 · 두께를 잰 시점 · 유지 시간 · 반복 수 없음 · microCT 11.5 % (뺀 뒤).
> · 카드 산술 (우리 값과 견준 줄): 300 MPa 보간 11.9–12.3 % — 분모가 1.64 였다면 랩 기준 10–13 % 안, 1.86 이었다면 1.64 기준 0.1–0.5 % 로 밖 (두 경우의 차 ≈12 %p = 창 폭 3 %p 의 4 배) · Heckel P_y 525 MPa (R² 0.977 · 분모 미확인) ↔ DEM 순수 SE 138 MPa (3.8 배 · 순위로 쓰지 않음).
> · 1-undecanethiol 4–5 wt% 코팅은 10.95 → 2.16 % (초록의 1.7 % 는 오차 막대의 아래 끝): 티올이 고체 부피의 ≈9 % 인데 셈법이 원문에 없어 윤활과 채움이 갈리지 않는다 (375 MPa 의 LPSC 부피 분율 차 −0.5 · +3.9 · +7.8 %p) [카드 산술 · 티올 밀도 0.84 가정] → **코팅으로 준 기공에 DEM 의 μ 를 맞추지 않는다** (같은 까닭으로 `qian2026_decanoate_coating_lpscl_moisture_interface` 의 10.1 → 6.9 % 도).
> · 우리 쪽 ① 후보 D0 · F-C1: 저장소의 첫 순수 LPSCl **가루 전체**의 유변 표적 — 내부 마찰각 35.72 ± 0.16° [인쇄 Table 1] · 점착 절편 3.1 kPa · 겉보기 밀도 0.560 → 0.904 g/mL (0 → 15 kPa) [판독 · 카드 산술] → μ · 구름 저항 · 점착을 기공과 따로 맞출 길.
> · 우리 쪽 ② 조건 R3: 375 MPa 펠릿의 미세경도 7.3 HV = 0.072 GPa — 성형압의 1/5 · 입자 경도의 1/8–1/20 → 입자 사이 결합이 약하다고 읽힌다 [카드 해석 · 압입자 모양 · 시편 두께 미기재] (닿으면 붙는 한 속도장 MPM 과 견줄 값싼 시험 후보).
> · ⛔ 10.9 % 를 "랩 기준의 외부 확인" 으로 쓰지 않는다 (분모 1.64 를 이미 넣은 말) · ⛔ tan 35.7° 를 입자 마찰 계수로 넣지 않는다 · ⛔ 5–15 kPa 의 각을 300 MPa 로 옮기지 않는다 · 되돌아옴 · 누른 채 / 뺀 뒤 짝 없음 · 누른 채 잰 σ 를 30 MPa 전지에 옮기지 않는다 · CCD (375 MPa 성형 · 인쇄 맨 것 0.8 ↔ 코팅 3.2 mA/cm²) 는 넓이 꼬리표 없이 옮기지 않는다 (라벨은 0.713 cm² 로 나눈 값으로 읽히고 SI 의 Li 박은 0.968 cm² 다).

> 2026-12-18 추가 — `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` [Sakuda13JCSJ] (A. Sakuda · A. Hayashi · Y. Takigawa · K. Higashi · M. Tatsumisago, *J. Ceram. Soc. Jpn.* 121 [11], 946–949 (2013) · DOI 10.2109/jcersj2.121.946 · 본문 4 쪽 · SI 없음) — **황화물 유리 SE 탄성 실측 원표 (초음파) · 'SE E ≈ 20 GPa · ν 0.3' 의 원전 · 계산 0**
> · 원문 [`Table 1` · p.947]: xLi₂S·(100−x)P₂S₅ 유리 열간 (100–240 °C · 360 MPa) E 18–25 GPa · 상온 360 MPa 14–17 · ν 0.27–0.33 · 75Li₂S 사다리 ρ 1.45 → 1.68 → 1.86 → 1.89 → 1.88 g/cm³ · E 8.8 → 15 → 20 → 21 → 23 GPa (상온 180 · 상온 360 · 100 · 150 · 190 °C) · 치밀 75Li₂S G 8.7 · ν 0.32 · Porz 'G 8.3' = 70Li₂S 240 °C 행.
> · 원문 [`Fig 2` · p.948 판독]: 75Li₂S 열간 막대 압축 기울기 ≈17 GPa (130 MPa 아래 · 판독 17.8) → 130–200 MPa 15.0 · 파괴 ≈178 MPa · 저자 *"small degree of plastic deformation"* · 초음파 23 과 '비슷' (26 % 차).
> · 카드 산술 [카드 §3-1 · §3-2]: 상대 밀도 (분모 = 같은 조성 열간 ρ) 상온 360 MPa 87.4–89.7 % · 180 MPa 77.1 % · E 비 상온 360 / 열간 0.64–0.68 · 치밀 75Li₂S K 20.8 · M 32.4 GPa · 우리 E_eff 1.35 대비 23 → 17.0× · 15 → 11.1×.
> · 우리 쪽: 단계 4 (순수 SE 탄성 입력 꼬리표 — E 는 압밀 밀도 함수) · 후보 D0 (연화 비 분모를 적는다: 23 · 15 · Sci. Rep. 24) · M0 · C 계열 (MPM ν 0.49 ↔ 실측 0.3 대 · 우리 MPM K 25.5 ↔ 실측 20.8 GPa · 전단만 연화 [카드 산술 · 우리 값]) · 압밀체도 치밀체의 0.64–0.68 배라 18× 연화는 기공 효과로 설명 안 됨 [카드 해석] · 'real-bulk 22–24' 앵커 범위 안 (23).
> · ⛔ 유리 LPS (LPSCl 아님) · 기하 밀도 · 분모 = 열간 펠릿 · 동적 (초음파) E · 압축 무릎 ≠ 항복 세기 (P_y 138 · σ_y 0.30 과 다른 양) — 입력 아닌 대조값 · 뒤쪽 [BenHadjAli26OW] 블록 'E 18.5 · ν 0.3' 중 18.5 는 이 논문에 없음 (McGrogan 측정값) · ν 0.3 은 0.27–0.33 범위의 한 행.

> 2026-12-27 추가 — `kim2025_halogen_rich_argyrodite_42_compositions_elastic_modulus_map` [Kim25Hal] (Y. J. Kim · S. Nahm · J.-H. Lee · H. Kim, *ACS Mater. Lett.* 7, 724–729 (2025) · DOI 10.1021/acsmaterialslett.4c02029 · 실험 · 계산 없음) — **SE 의 할로겐 비를 바꾸면 열처리 펠릿의 초음파 E 는 Li₆PS₅Cl (21.29 GPa) 에 견주어 +1 – −31 % 안에서 움직인다.  Br 이 없으면 Cl 을 늘려도 거의 그대로고, 할로겐이 1.6 이면 Br 이 0.1–0.5 만 들어가도 16–19 % 낮다 (0.1 은 Fig. 4b 등고선 색 판독) → 조성마다 우리 입력 E 를 바꿀 근거로 쓰지 않는다.**  Li₇₋zPS₆₋zCl_(z−x)Br_x (z = 할로겐 전체 · x = Br) 42 조성 · 가루 펠릿 454 MPa 1 분 (SI · 본문은 370 MPa) · 누르고 뺀 뒤 · ⛔ **펠릿 밀도 · 두께 · 되풀이 · 오차가 원문에 없다**.
> · 원문 [SI Table S4 · 500 °C 열처리]: E 14.8–21.6 GPa · Li₆PS₅Cl 21.29 (전단 G 8.45 · 체적 B 14.82) · Li₆PS₅Br 20.70 · Li₅.₅PS₄.₅Cl₁.₅ 21.59 (같은 줄의 G · B 로 되셈하면 19.40 [카드 산술] · 저자의 지도는 인쇄값 쪽 → 19.4–21.6 으로 둔다) · z 1.6 에 Br 0.2–0.5 는 17.19–17.85 · Br 만 1.6 이면 14.77.  볼밀 그대로인 가루는 12.1–16.7 GPa 이고 열처리가 평균 25 % 높다 [본문 p.727].
> · ⛔ **Table S4 의 z 1.6 · x 0.1 과 0 (Li₅.₄PS₄.₄Cl₁.₆) 의 E 15.19 · 15.48 은 볼밀 시료의 값이 잘못 들어간 것으로 읽힌다** (이름도 BM · E · G · B 가 Table S3 과 같다).  열처리 값은 Fig. 4b 의 색으로 ≈17.3 · ≈21.2 GPa [판독 ±0.3 · ±0.5].  저자가 고른 'E < 18 GPa · σ > 8 mS/cm' 조성은 표의 열처리 값만 쓰면 42 가운데 3, 지도 판독까지 쓰면 4 다 (넓은 구역 11 점 가운데 3 · 모두 Br 이 들어 있다).
> · 조성 효과와 밀도 효과를 못 가른다 [카드 산술]: 열처리 40 조성을 z · x 로 직선 맞춤하면 R² 0.51 · 남는 흩어짐 1.2 GPa.  황화물은 상대밀도 1 %p 에 초음파 E 가 3–5 % 바뀌므로 (`sakuda2013_jcsj_…` 유리 등) 이 흩어짐은 밀도 1–2 %p, 조성 폭 전체는 7–13 %p 로도 나온다.  할로겐의 방향은 카드끼리 갈린다 (Li₆PS₅Cl → Li₆PS₅Br: 이 논문 −3 % · `kraft2017_…` 음속 −14 % (E 로 옮기면 ≈−17 % [카드 산술]) ↔ `lee2025_heckel_…` 나노압입 +11 % · `deng2016_…` DFT +14 %.  Li₆PS₅Cl → Cl₀.₅Br₀.₅: 이 논문 −5 – −8 % · `lee2026_mechanical_…` AFM −5 % · 우리 DFT −9 %).
> · 우리 값과 견준 줄 [판정 안 함]: 우리 DFT E_VRH 22.06 GPa (Li₆PS₅Cl) 와 21.29 는 가깝지만 같은 줄의 B 14.82 는 우리 B₀ 26.23 의 57 % 라 검증으로 쓰지 않는다.  Br 없이 Cl 만 늘린 Li₅.₄PS₄.₄Cl₁.₆ 은 우리 DFT 가 27.66 (+25 % · 음이온 배열도 질서 → 무질서로 달라 할로겐만의 차이가 아니다) 이고 이 논문은 지도 판독으로 거의 0 % 다.  DEM E_eff 1.35 · MPM E 1.53 GPa 는 압밀에 맞춘 연화 값 (14–18 배) 이라 조성 차 (가장 큰 비 1.5 배) 를 여기에 곱하지 않는다.
> · 쓸 것: SE 를 Br 없는 Cl 많은 조성으로 바꾸는 계산에서는 E 를 묶고, 조성별 압력–기공 곡선 (항복 쪽) 을 먼저 구한다 — 이 논문에는 경도 · 항복 · 압밀 · 탈압이 없다.  Br 이 섞인 조성은 E 를 Li₆PS₅Cl 보다 낮춘 민감도로 본다 [제안]: z 1.6 은 15–20 % (Br 만이면 30 %) · z 1.4–1.5 는 Br 0.1–0.4 에서 7–11 % · 0.5 이상에서 14–24 % · z 1.2–1.3 에 Br 0.3–0.6 은 15–26 %.  문헌 탄성 표는 E = 9BG/(3B + G) 로 되셈하고 받는다 (여기서는 84 줄 가운데 여섯 줄이 어긋남).  DEM 한계 · 소성 계산의 말 없음.

> 2026-12-18 추가 — `hayashi2016_sulfide_se_interface_formation_bulk_assb_li_na_review` [Hay16FER] (A. Hayashi · A. Sakuda · M. Tatsumisago, *Front. Energy Res.* 4:25 (2016) · DOI 10.3389/fenrg.2016.00025 · 리뷰 본문 13 쪽 · SI 없음) — **같은 그룹 리뷰 · 75Li₂S / 75Na₂S 유리 냉간 압밀 곡선 (그림 2A) · 영률 (그림 2B) 재인쇄 · 계산 0**
> · 원문 [`Fig 2A` · p.4 판독]: 상대밀도 Li 54.2 → 75.4 → 85.6 → 90.4 % · Na 57.3 → 80.3 → 90.8 → 94.1 % (36 · 180 · 288 · 359 MPa · 19 점씩 · 숫자 인쇄 0) · 같은 압력에서 Na 가 3–7 %p 높음 · 360 MPa 단면 SEM 삽입.
> · 원문 [`Fig 2B` · p.4]: 영률 Li₂S–P₂S₅ 18–25 · Na₂S–P₂S₅ 15–19 GPa [인쇄] · 75 % 조성 Li 22.9 · Na 19.2 [판독] · 냉간 치밀화 = *"room-temperature pressure sintering"* · Na 가 잘 눌리는 이유는 입계 확산 가설 (정성).
> · 원문 [p.6 · p.9 · p.10 · 정성]: 4.6 V 충전 뒤 LiCoO₂ 균열 · 입자 사이 빈 곳 증가 (그림 7) · Na a-TiS₃ 전극 부피 변화로 접촉 손실 · AB 가 완충 (그림 11) · 냉간 Li–SE 계면에서 Li 가 SE 입계 · 빈 곳으로 석출 (Nagao 2013 인용) · 섞은 70:30 ↔ SE 코팅 LiCoO₂ 90:10 단면 (그림 4).
> · 카드 산술 [카드 §3-2]: 판독값 Heckel 꼴 P_y Li 211 · Na 157 MPa (전 구간) · 36–200 MPa 241 · 188 · 200–360 MPa 173 · 144 · 87 / 90 % 에 닿는 압력 Li ≈310 / 352 · Na ≈237 / 275 MPa · 빈 곳 Li 300 / 360 MPa ≈13.8 / 9.6 % · Na 8.5 / 5.9 %.
> · 우리 쪽: 단계 4 (순수 SE 압밀 곡선 대조값 후보 · Li ↔ Na 조성 차를 항복 세기 차로 넣어야 재현) · 단계 0 (Li 가 기공으로 석출 → 기공 연결성) · 단계 6 (균열 · 부피 변화 · 접촉 손실 정성 시나리오) · 후보 D0 (연화 비 분모 22.9 · 19.2 → 우리 E_eff 1.35 대비 17× · 14× [카드 산술]) · 우리 Heckel P_y 138 MPa 와는 '같은 자릿수' 까지만 (구간 따라 173–241) · 랩 순수 SE 기공률 10–13 % 는 이 곡선의 300–360 MPa 영역과 겹쳐 보이나 재료 · 분모가 달라 판정 안 함 [카드 해석].
> · ⛔ 유리 LPS / NPS (LPSCl 아님) · 상대밀도 분모 · 밀도 측정법 · 입도 · 가압 시간 [미확인] · 리뷰 재인쇄 (원전 Sakuda 2013b · Nose 2015) · p.5 'Figure 2A' 는 그림 4A 를 잘못 가리킴 · 위 [Sakuda13JCSJ] 블록과 영률 원전이 같음 (중복 소환 주의).
> 2026-12-18 추가 — `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` [Cox26Press] (J. L. Cox · J. M. Hemingway · J. A. Quirk · E. Lu · J. A. Dawson, *npj Energy Mater.* 1, 7 (2026) · DOI 10.1038/s44456-026-00009-1) — **⚠ 문헌 DFT 값 (단결정 벌크 주기 셀 52 원자 · 등방 정수압 0–10 GPa · 0 K 이완 / 600–1050 K AIMD) · DEM 입력이 아니다.**
> · 원문 [인쇄]: 서론 적층압 ~20–100 MPa (ref 41 인용) · 계산 압력 0 · 1 · 2 · 3 · 4 · 10 GPa — 저자 *"far beyond the scope of typical device operation values but are appropriate for probing intrinsic or limiting behaviour"* (p9) · 체적 계수 28.7 / 29.0 GPa 는 Deng 2016 인용 · 입자 · 접촉 · 기공 · 소성 0.
> · 원문 [판독]: 600 K σ 0 → 1 GPa Cl −30 % · Br ≈−1 % · Cl₀.₅Br₀.₅ −13 % · Cl₀.₂₅Br₀.₇₅ −6 % · Cl₀.₇₅Br₀.₂₅ −18 % (`Fig. 7a` · 75 % 무질서).
> · 카드 산술: 최저 1 GPa = 우리 300 MPa 의 3.3 배 · 300 MPa ↔ 단결정 부피 변형 ≈−0.9 ~ −1.1 % (1 GPa 판독 선형 · 인용 B 28.7 · 우리 B₀ 26.23) · 600 K σ 의 0.3 GPa 선형 축소 ≈0–9 % (선형 가정 · 52 원자 · 배열 하나).
> · 우리 쪽: DEM 입력값 0 · 결과 전 대조 항목 1 = 단계 7 수송 계산의 '펠릿 벌크 σ 압력 무관' 가정 — 방향 (누르면 줄면 줄지 늘지 않음) 과 크기 자릿수 (0.3 GPa 에서 10 % 안팎 이하) 만 · [Gao27Strain] · `wang2024_hot_pressed_lpscl_pressure_invariant_conductivity` 와 같은 방향.
> · ⛔ 할선 B ≈33 GPa (0–1 GPa) 나 인용 28.7 GPa 로 우리 DEM 연화 전 E (24.3 GPa) 를 '지지' 한다고 쓰지 않는다 (체적 계수 ≠ 영률) · ⛔ 600 K σ 숫자를 상온 펠릿 σ 의 압력 의존으로 쓰지 않는다 · ⛔ 접촉 목 국소 응력이 GPa 급이라는 가설을 이 논문이 검증했다고 쓰지 않는다.
> 2026-12-21 추가 — `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` [Li25TempLPSC] (Z. Li · J. Huang · X. Ren · J. Li · R. Xiao · H. Li, *J. Power Sources* 640, 236632 (2025) · DOI 10.1016/j.jpowsour.2025.236632) — **⚠ 문헌 MLIP 계산값 (질서 Li₆PS₅Cl 주기 셀 · (001) 진공 슬랩 · 400–1200 K DPMD) · DEM 입력이 아니다.**
> · 원문 [인쇄]: 압력 = NpT 0 bar 와 정적 DFT 응력 두 점 23.54 (10.130 Å) · 9.60 kBar (10.230 Å) 뿐 · 입자 · 접촉 · 기공 · 소성 0 · 슬랩 = 진공 자유 표면 (저자: 입계 · 계면은 *"still complex processes that need to investigate in the future work"* · p5).
> · 원문 [인쇄 · SI `Table S4`]: 슬랩 표면 3 층 / 안쪽 D 비 400 K 1.939 · 600 K 1.011 · 넘나듦 400 K 10 / 5 · 600 K 45 / 35.
> · 카드 산술: 격자 1 % (10.13 ↔ 10.23 Å) ↔ 정적 응력 차 1.39 GPa = 우리 300 MPa 의 ≈5 배 · μm 입자에서 표면 3 층 (nm 대) 부피 비율 10⁻³ 자릿수 → 표면 D ≈2 배 (400 K) 는 펠릿 유효 σ 에 안 보이는 크기.
> · 우리 쪽: DEM 입력값 0 · 결과 전 대조 항목 1 = 단계 7 수송 계산에 '자유 표면 수 nm 의 D 증가는 μm 입자 유효 σ 에 영향 없음' 한 줄 · 압축 (격자 ↓) → σ ↓ 방향은 [Cox26Press] · [Gao27Strain] 과 같음.
> · ⛔ 슬랩 '표면' 을 입자 접촉면 · 입계로 읽지 않는다 · ⛔ 슬랩 안쪽도 벌크 모델의 2.7 배 (600 K) 라 '표면 기여' 크기를 쓰지 않는다 · ⛔ D · σ 절대값 (그림 사이 10 배 · σ₃₀₀ 재현 안 됨) 을 쓰지 않는다.

> 2026-12-21 추가 — `palmer2026_soft_oxyhalide_garnet_hetero_electrolyte_contact_low_pressure_reservoir_free` [Pal26EES] (M. Palmer · V. K. Singh … J. Janek · J. Sakamoto · L. F. Nazar, *Energy Environ. Sci.* 19, 3283–3299 (2026) · DOI 10.1039/d5ee07777j) — **⚠ 옥시할라이드 · 가넷 계면 논문 · LPSCl 은 대조군 · DEM 0 · 2D 상장 모델 방법 미기재 · DEM 입력이 아니다.**
> · 원문 [인쇄 p.3–4]: LPSCl (NEI ≈1 µm) 120 MPa 3 분 상대밀도 74 % (분모 1.64 g/cm³) · LNOC 96 % (2.61) · 압축 일 (≈310 MPa · 2 mm 상당 질량) LPSCl 4.7 · LNOC 4.6 · LTOC 4.5 · LAOC 3.1 J · 미세압입 H LAOC 0.18 · LNOC 0.42 · LTOC 0.38 GPa · LPSCl 2 GPa (문헌 나노압입) · 모델 σ_y = H/3 · 크리프 = 압밀 주 기전 가정.
> · 원문 [인쇄 · 판독]: 탈압 55 → 7.2 MPa σ 감소 라벨 LPSCl −56 % · 판독 −33 ~ −37 % (그림 1f) — σ 는 두께 고정으로 셈 (SI 그림 S6 캡션) · 2D 모델 120 MPa 3 분 상대밀도 LPSCl 꼴 (경도 600 MPa) ≈0.77 · LAOC 꼴 (200 MPa) 34 s 에 1.0 [판독 그림 2b].
> · 카드 산술: σ_y = H/3 셈이면 우리 MPM σ_y 0.30 GPa ↔ H ≈0.9 GPa (문헌 LPSCl H 1.41–2.0 GPa 의 절반 안팎 · 정의 대조 · 판정 아님) · SI 질량 ÷ 부피로 다이 6.35 mm (원문 '6 mm') · 1000 kgf = 309.7 MPa.
> · 우리 쪽: 단계 4 결과 전 대조 후보 1 (LPSCl ≈1 µm · 120 MPa 3 분 · 1.64 분모 · 뺀 뒤 → 74 % — 랩 표준과 다른 압력의 문헌 값 · 판정 안 함) · 단계 6 '두께를 안 잰 탈압 σ 는 되돌아옴 대조가 아니다' 한 줄 · 후보 M0 · C′ (경도 → 항복 H/3 의 연속체 선례) · R6.
> · ⛔ LPSCl 74 % 를 압밀 곡선의 점으로 맞추지 않는다 (측정법 [미확인]) · ⛔ 모델 상대밀도 · 경도 600 MPa 를 LPSCl 물성으로 쓰지 않는다 · ⛔ 탈압 σ % 를 되돌아옴 양으로 쓰지 않는다.

> 2026-12-24 추가 — `kutsch2026_springback_predensified_sulfide_se_binder_sheets_operation_pressure` [Kut26JES] (T. Kutsch · R. J. Schuster · M. Bohn · G. Conforto · H. A. Gasteiger, *J. Electrochem. Soc.* 173, 220509 (2026) · DOI 10.1149/1945-7111/aea9d1) — **⚠ LPSCl + 고분자 바인더 분리막 시트 실험 · 활물질 0 · DEM 0 · '되돌아옴' = 전도도 손실 (두께가 아니다) · DEM 입력이 아니다.**
> · 원문 [인쇄 p.5 · p.9–14]: 590 MPa ≈5 분 → 완전히 뺌 → 20–70 MPa · 120 분 · 25 °C · 완충 집전체 → σ 손실 (590 MPa 로 누른 채 잰 값 대비) HNBR 1.7 · 3.4 · 16.0 vol% ≈16 · 22 · 66 % · 8.2 vol% 는 ≈44 % (p.10) 와 ≈54 % (p.13) 두 값 · 막대에서 다시 셈하면 (1.7 · 3.4 · 8.2 · 16.0 vol%) 17 · 22 · 45 · 67 % [카드 산술] · 순수 LPSCl 펠릿 ≈8 % @20 MPa (p.12 · 완충 집전체를 썼는지는 안 적힘) · 그 압력으로 누른 시료의 기공 (8.2 vol% HNBR · 원문은 그 운전압에 놓인 시료의 값으로 적음 · 두께를 잰 때 [미확인]) 20 · 40 · 70 · 590 MPa ≈33 · 29 · 23 · 3 % (분모 1.64 g/cm³ 로 보임) · 뺀 뒤 기공도 ≈3 % 그대로라고 적지만 잰 법과 때가 없다.
> · 원문 [판독 `Fig. 3`]: 같은 590 MPa 시트를 20 MPa 에서 뻣뻣한 SUS 다이로 재면 0.163 (다이를 뗐다 다시 닿음) · 0.250 (떼지 않음), 완충층 0.553 · 파우치 0.544 mS/cm ↔ 누른 채 1.03 → 전극 접촉과 시트 안 손실이 따로 있다.  조성이 비슷한 시트 (LPSCl + HNBR 4.3 wt% · 누르기 전 σ 는 이 논문 시트의 약 두 배) 를 뻣뻣한 전극으로 잰 `heck2026_…` 은 누를수록 σ 가 내려가 방향이 반대다 (kutsch2026 카드 §16).
> · 카드 산술 (우리 값과 견준 줄): 590 → 70 MPa 의 SE 고체 팽창 = 이 논문이 인용한 K 22 GPa 로 2.4 % ↔ 우리 MPM K 25.5 · DFT B₀ 26.23 GPa 로 2.0–2.1 % (같은 크기) ↔ 우리 **DEM 은 K 1.125 GPa** (E_eff 1.35 · ν 0.3) 라 이 논문의 고무 바인더 (HNBR ≈2 · PIB ≈2.5 GPa) 보다 무르다 → D0 의 탈압 되돌아옴은 재료가 아니라 연화와 이력 비 (k̂₂/k₁ = 5 → 겹침 20 % 회복) 의 값으로 읽는다 [카드 해석].
> · 우리 쪽: 단계 6 결과 전 대조 항목 1 (바인더 없는 LPSCl · 590 MPa → 완전 탈압 → 20 MPa 재가압 → σ 손실 6.5–8 % = 크기 표지 · 이웃 카드에서 모은 순수 SE 자료의 감압 손실은 저마다의 구간 (끝 압력 7–50 MPa · 예: `doux2020_…_jmca` 70 → 20 · faka2026 200–300 → 50 MPa) 에서 11–57 %, 8 MPa 에서 0–0.12 MPa 로 내린 냉간 펠릿은 90 % 를 넘고 (wang2024 · larson2025), 우리는 300 MPa 라 판정 안 함) · 단계 6 · 7 보고 칸에서 '판–시트 분리' 와 '시트 안 접촉' 을 나눔 · 단계 0 분모 표기 (원문 ≈3 % 는 1.86 이면 13–14 %) · 후보 A (SE 한 속도장이 놓치는 몫 = 이 590 MPa 펠릿이라면 ≈8 % 안 · 300 MPa 에서는 모름 [카드 해석]).
> · ⛔ 바인더 시트의 17–67 % 를 우리 (바인더 없는) 탈압 계산의 목표로 쓰지 않는다 · ⛔ 전도도 손실을 두께 · 부피 되돌아옴으로 옮기지 않는다 (두께 보고 없음 · 뺀 뒤 기공은 잰 법 없는 값) · ⛔ '바인더 ≈30 % 팽창' 을 측정값으로 쓰지 않는다 (문헌 K 로 셈) · ⛔ 8.2 vol% HNBR 을 한 값으로만 옮기지 않는다 (45 ↔ 54 %).

> 2026-12-27 추가 — `meyer2026_ptfe_dry_graphite_electrode_springback_viscoelastic_calendering` [Meyer26SB] (B. G. Meyer · W. Du · E. Liotti · E. Darnbrough · J. Lewis-Fell · P. R. Shearing · P. S. Grant · G. Matthews, *Energy Storage Mater.* 91, 105482 (2026) · DOI 10.1016/j.ensm.2026.105482 · 실험 · 입자 계산 없음) — **PTFE 흑연 건식 시트의 "40 % 넘는 되튐" 은 분모가 롤 틈인 값이라, PTFE 를 넣은 우리 양극과는 경향만 견준다.**  정의 = (압연 약 1 시간 뒤 두께 − 유효 롤 틈) ÷ 유효 롤 틈 · 집전체 · 고체전해질 · 탄소 없는 자유 시트 · 선압 250 N/mm (MPa 는 원문에 없음).
> · 원문 [Fig. 2d · f 판독 · 오차는 표준편차 1–5 %p]: 20 °C 에서 PTFE 0.5 · 1 · 2 · 5 wt% → 13–18 · 23 · 30 · 41–43 % (0.5 와 5 wt% 는 두 그림의 값이 다르다 · 본문은 15 → 44 %), 5 wt% 를 200 °C 롤로 누르면 10 %.  롤 자체의 눌림을 보정했다는 말이 없고 (빠졌다면 모든 값이 크게 나온 것이고 200 °C 의 작은 값이 가장 흔들린다), 표의 두께와 그림의 롤 틈으로 되살린 값은 0–7 %p 작다 [카드 산술].  함량마다 롤을 지난 횟수가 같은지도 분명하지 않다.
> · ⛔ **"데워 눌러 되튐을 줄이면 더 촘촘해진다" 로 옮기지 않는다**: 5 wt% 의 뺀 뒤 기공은 20 °C 34.8 ± 1.3 ↔ 200 °C 35.0 ± 0.7 % 로 같다 (무게–치수 · 분모 PTFE 2.20 · 흑연 2.26 g/cm³) [본문 Table S5].  두께가 166 → 111 µm 로 얇아진 만큼 길이가 ≈24 → ≈35 mm 로 늘었다 [본문 Fig. S1].  롤 틈 안의 기공은 재지 않았다.
> · 우리 값과 견준 줄 [판정 안 함]: PTFE 를 넣은 우리 건식 양극은 둘이고 (표지 SBE = 1.0 wt% · DBE = 0.5 wt%) 함량만 보면 이 논문의 23 · 13–18 % 자리지만, 우리 되튐 값은 이 문서에 없고 (F-SB1 항목 = springback 축이 비어 있음) 활물질 (흑연 ↔ NCM) · SE 유무 · 구속 (옆으로 늘어남 ↔ 다이) · 분모가 모두 다르다.  다른 논문 `horst2025_…` 는 PTFE 를 2 wt% 로 두고 활물질을 바꿔 다이에서 눌렀는데, 꺼낸 뒤 부피 회복이 판상 흑연 36.9 ↔ NCM622 13.2 % 로 갈린다 (분모 = 다이 안 최소 부피 · 최대 응력 51 ↔ 290 MPa · 도전재 양도 다름 · 이 논문의 흑연은 구형 MCMB 라 꼴이 다르다).  우리 DEM · MPM 에는 바인더 역학이 없어 이 몫을 내지 못한다.
> · ⛔ 완화 시간 2.8 · 57 초 (20 °C · 5 wt%) 는 **변형을 0.5 로 고정하고 잰 응력 풀림의 시간**이다.  두께의 시간 곡선은 재지 않았고 (초록은 되돌아옴의 동역학을 맥스웰 모형으로 그렸다고 적는다), 선형 점탄성으로 두면 되돌아오는 시간은 이보다 길다 (≈4 · 84 초) [카드 산술].  시트의 탄성계수 2–42 MPa 는 다공 흑연 시트 전체의 값이라 (이 시료의 기공은 원문에 없고, XCT 용 1 · 5 wt% 시트가 45–46 %) DEM E_eff 1.35 · MPM E 1.53 GPa 와 견주지 않는다.  PTFE 0 wt% 대조가 없어 섬유망의 몫도 갈라지지 않는다.
> · 쓸 것: 단계 0 의 되돌아옴 등록 칸 (분모 · 잰 시각 · 구속 · **넓이 변화**) 과 단계 6 에 맞댈 실험 설계 [제안] = 같은 양극에서 PTFE 0 ↔ 0.5 ↔ 1–2 wt% 를 300 MPa 로 누르고 누른 채 · 다이 안 압력 0 · 꺼낸 뒤 (1 분 · 1 시간 · 1 일) 두께와 지름을 두 온도에서 잰다 → PTFE 0 의 절편 = 접촉 · 입자 몫, 기울기 = 섬유 몫.  모델에 넣을 값은 없다 · DEM 한계와 소성은 말 없음.

> 2026-12-27 추가 — `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` [Schub26Press] (J. Schubert · P. Minnmann · S. Kremer · J. K. Eckhardt · A. Bielefeld · J. Janek, *ACS Electrochem.* 2, 1583–1597 (2026) · DOI 10.1021/acselectrochem.6c00144 · 실험 · DEM 0) — **탄소 없는 NCM82 + LPSCl (70 : 30 wt) 양극을 375 MPa 로 다 누른 뒤 2 ↔ 375 MPa 를 오르내리며 전자와 이온을 따로 쟀다 — 압력을 낮추면 전자가 이온보다 훨씬 많이 준다 · 같은 압력이라도 빼지 않고 내렸는지 (내림) · 뺐다가 다시 걸었는지 (다시 걺) 에 따라 전자가 ≈2 배 갈린다 · 첫 압밀 곡선이 아니다.**
> · 원문 [Fig. 4a · 5b · 7b · S14 판독 + 카드 산술 · 375 MPa 누른 채 = 1 · 시료 2–3 개 평균 (순수 CAM 펠릿은 시료 수 없음) · 두께 상수]: **내림** (빼지 않고 줄임) 50 MPa 전자 0.52–0.56 · 이온 0.99–1.06 / 2 MPa 전자 0.13–0.31 · 이온 0.58–0.86 (띠가 넓고, 남은 전극 접촉이 조금 섞였을 수 있다는 저자 유보가 있다).  **다시 걺** (2 MPa 까지 뺀 뒤 다시 올림 · 세 번 오르내린 가운데 둘째) 50 MPa 전자 0.24–0.33 · 이온 0.77–0.85 (세 번을 다 넣으면 0.23–0.35 · 0.77–0.93).  50 MPa 의 내림 ↔ 다시 걺: 순수 CAM 펠릿 0.52 ↔ 0.26 · 순수 SE (체가루) 0.92–1.00 ↔ 0.79–0.91.  2 → 375 MPa 배수 전자 5.9 · 6.6 · 6.4 · 3.5 (본문 *"fivefold"*) · 이온 1.5 · 1.5 · 1.2 · 1.8 (SE D₅₀ 25 · 8.4 · 5.4 · 4.3 µm · 끝은 밀링 가루).
> · 왜 [Fig. S15 판독]: 전자 저항에서 CAM–CAM 계면이 입자 속의 ≈8–55 배 (375 MPa) 이고 압력 의존도 그쪽이 정한다.  이온 쪽의 하중 가림 (*"may be shielded"* p.1591) 은 저자의 해석이다 — 응력 측정 0.
> · 우리 값과 견준 줄 [판정 안 함]: 우리 σ 삼중항은 300 MPa 한 압력에서 얼린 구조라 압력 의존 · 이력을 내지 않는다 → 견줄 수 있는 것은 갈래 (전자는 AM–AM 접촉이 지배 ↔ 우리 폼 √A_AM–AM) 뿐이다.  절대값은 σ_el,eff 0.02–0.40 ↔ 우리 σ_e ≈1–3 mS/cm (우리는 CAM 이 많고 · 표면막 저항이 없고 · 솔버 σ_AM 50) · 순수 CAM 펠릿이 누른 채 3.3 → 23.9 mS/cm 로 움직이므로 σ_AM 비교에는 압력 칸이 필요하다.  AM–AM 을 Hertz 로 두면 √A ∝ P^(1/3) 이라 2 → 375 MPa 에 5.7 배 [카드 산술] — 전체 배수는 비슷하지만 실측 구간 지수가 0.15 → 0.4 → 0.95 로 변해 우연히 맞은 것으로 둔다 [카드 해석].
> · 우리 쪽: 단계 6 · 7 결과 전 대조 항목 1 = "다 누른 복합 침대를 50 MPa 로 내리면 AM–AM 망의 σ_e 가 SE 망의 σ_ion 보다 훨씬 많이 준다" (순서만 · 크기 표지는 우리 계산과 같은 길의 것을 쓴다: 50 MPa 내림 전자 −44 ~ −48 ↔ 이온 +6 ~ −1 % · 다시 걺 −67 ~ −76 ↔ −15 ~ −23 % (세 번을 다 넣으면 −65 ~ −77 ↔ −7 ~ −23 %) · 합격 기준 아님) · 적을 칸 = 내림 / 다시 걺 · 앞서 겪은 최대 압력 · 두께 고정 여부 · 판–시료 접촉을 뺐는지 (탄소층이 없으면 2 MPa 겉보기 저항 ≈26 kΩ ↔ 397 Ω).  [Kut26JES] 의 순수 펠릿 ≈8 % 는 590 MPa 에서 완전히 뺐다가 20 MPa 를 다시 건 값이라 이 논문 순수 SE 의 다시 걺 25 MPa (2 MPa 까지만 뺌) 와 견준다 — D₅₀ 8.4 µm 가루 (SE-M · −8 ~ −11 %) 만 비슷하고 25 · 5.4 µm 가루 (SE-L · SE-S · −19 ~ −28 %) 는 더 크게 잃는다 · 누른 압력 · 가루 · 전극이 달라 까닭은 못 정한다.
> · ⛔ 내릴 때 두께 · 기공 · 응력이 없다 → 되돌아옴 양의 근거로 쓰지 않는다 · ⛔ 상대밀도 (Fig. S9 · 복합 0.73 → 0.87) 의 분모 [미확인] · ⛔ "SE 입경은 압력 의존에 영향 없음" 은 이온 쪽에서 자료가 받치지 않는다 (배수 체가루 1.23–1.54 · 밀링 1.80 · 시료 2–3 개라 입경 탓이라고도 못 한다 · 인용은 결론 절의 *"we cannot confirm an influence"*) · ⛔ SE 가 CAM 과 같거나 더 커서 크기비가 우리와 반대다 — 더 작은 SE 는 재지 않았고, 저자는 달라질 수 있다와 비슷할 것이다를 둘 다 적는다 (p.1591) · ⛔ 충방전하지 않은 CAM.  DEM 한계: 말 없음 · 소성: 탄소성까지 넣은 복합체 모델링이 통찰을 줄 수 있지만 *"beyond the scope"* (p.1588).

## B. 전달 삼중항 — σ_ionic은 교차검증, σ_e/σ_thermal은 우리만

> 🆕 **2026-12-21 추가 — [Ou24GB]** (`papers/ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning.md` §3-6 · §7-2 — DFT/MLIP 트랙 digest · Y. Ou · Y. Ikeda · L. Scholz · S. Divinski · F. Fritzen · B. Grabowski, *Phys. Rev. Materials* 8, 115407 (2024) · DOI 10.1103/PhysRevMaterials.8.115407) — **⚠ 문헌 MLIP 계산값 (원자 입계 3 종 · 300 K Arrhenius 외삽 · Wiener 경계) · DEM 입력이 아니다.**
> · 원문 [인쇄 · p.17]: *"the impact of GBs becomes nearly negligible above a grain size of 1 µm"* · 실험 입도 ≈1.5 µm 와 맞음 · 저자도 미세구조를 명시한 연속체 계산이 필요하다고 적음 · 입자 · 접촉 · 기공 · 압력 0.
> · 원문 [판독 `Fig. 13a`]: 1 µm 결정립 D_macro — 무질서 벌크 다결정 ≈2.0–2.2 (벌크 2.2) · 질서 ≈0.012–0.013 (벌크 0.012) ×10⁻⁷ cm²/s.
> · 카드 산술: GB 부피 분율 f = H_GB·δ̄/d = 2.9105 × 24.0 Å / 1 µm ≈ 0.7 % · Wiener 저대비 조건 (D 비 < 10²) 은 무질서 다결정 (최대 85) 안 · 질서/무질서 섞음 (184) 밖.
> · 우리 쪽: DEM 입력값 0 · 결과 전 대조 항목 1 = 단계 7 수송 계산에 'µm 입자 안의 원자 입계는 유효 σ 에 거의 영향 없음 → σ 격차는 접촉 · 기공 · 압력 항에서 찾는다' 한 줄 · [Ou26MS] (FE 1 µm D_macro/D_bulk 0.993) 와 같은 방향.
> · ⛔ 이 논문의 '결정립 (grain)' 을 DEM 입자 · 접촉 목으로 읽지 않는다 · ⛔ GB D · δ · γ · Λ 를 DEM 입력 (영률 · 항복 · 마찰) 으로 쓰지 않는다 · ⛔ `Fig. 13b` (저대비 조건 밖) 를 우리 미세구조 섞음 근거로 쓰지 않는다.

> 🆕 **2026-12-08 추가 — [Hong26ZrLS]** (`papers/hong2026_high_valence_cation_lattice_expansion_li2s_cathode.md` §3h · §5.1 · §5.10 — DFT 트랙 (Li₂S 양극 도핑) digest · AM = Li₂S 전환형): **AM 고유 전도도를 변수로 둔 2D COMSOL** (옴 전도 두 식 + BV · 두께 20 µm · 육각 타일 3 상 균등) — Li₂S 전자 · 이온 전도 배율 ×1 → ×10⁵ 에서 과전압 figure-read ≈180 → 1 mV · 어느 하나만 10²–10³ 배로 올려도 크게 준다 (L 자 등고선). 입력 Li₂S σ_e 1×10⁻⁹ S cm⁻¹ 는 자기 실측 (< 10⁻¹²) 보다 ≥10³ 배 높고 탄소 · LPSC σ · i₀ · 상 분율 미기재 → 숫자 이식 금지 · '전도 AM 이 입자 가장자리 전류 열점을 푼다' 는 정성만. 우리 σ_AM (NCM 전자) 앵커와 같은 양이 아니다 (AM 이 다르다).

> ⭐ **2026-11-10 추가 — [Kato16] 후막 · 셀 수준 지표의 *정의 사례* 넷 (`papers/kato2016_high_power_assb_lsipscl_superionic.md` §3d · §3g · §3i · §7g — DFT 트랙 digest · LGPS 형 SE · 우리 DEM 기준값은 이 브랜치에 아직 없다).**
> - **기준 상태 인자**: 같은 LSiPSCl 의 가열 펠렛 (90 %) 25.3 ↔ 압분 (75 %) 14.0 mS cm⁻¹ = **1.81** (`Table S3`) — 같은 그룹 `kato2018_thick_electrode_assb_cycle_tortuosity` 의 LGPS 소결 8.3 ↔ 냉간 3.2 = **2.59** 와 한 쌍. σ₀ 를 소결 · 가열 펠렛 값으로 잡으면 냉간 압밀 복합체 전도를 1.8–2.6 배 과대평가하는 문헌 사례 (값 이식 금지 · 배수의 *존재* 만).
> - **셀 안 분리막 유효 σ**: 240 µm LGPS 분리막 / R0 3.68 Ω cm² (`Table S5` · 25 °C) → **≥ 6.5 mS cm⁻¹** (우리 산수 · R0 에 다른 옴 성분이 섞이면 하한) — 표 값 (95 % 소결 12) 의 0.54 배 · kato2018 냉간 펠렛 (3.2) 의 2 배. ⛔ 압밀 · 운전 압력이 **논문에 없다** → 우리 압밀 축의 대조점으로 못 쓴다.
> - **초후막 (308 / 321 µm · 1 C 8 mA cm⁻²) 이 2016 년에 이미 있었다** (`Fig. S12` · `Table S6`) — kato2018 600 µm (15.7 mAh cm⁻²) 의 전신 (0.125 C 에서 ≈ 7.4 mAh cm⁻² · 우리 산수 — kato2018 SI `Fig. S1` 판독 ≈ 7.7 과 같은 급). ⚠ `Table S6` 산수가 안 맞는다: (a) 25 µm · 1 C 0.93 mA cm⁻² 면 복합 양극이 고체 이론 밀도의 **≈ 111 %** · (b) 308 µm 도 ≈ 97 % (LCO 5.05 · LGPS 2.05 · AB 2.0 g cm⁻³ 가정) → 후막 문헌을 옮길 때 **로딩 · 두께 · 밀도 세 값을 같이 검산**한다.
> - **셀 질량 정규화**: 같은 셀이 LiCoO₂ 기준 297.7 → 셀 기준 16.4 Wh kg⁻¹ (×1/18 · `Table S4`) · 전고체 16–33 < 자기 Li 이온 셀 73 Wh kg⁻¹ — 240 µm SE 분리막이 셀 질량의 ≈ 절반 (우리 산수 · 밀도 가정). 그리고 "고체는 확산 한계가 없다 (t ∼1)" 의 첫 실험 그림 (`Fig. 5` · Li 이온 셀만 ≈ 22 mA cm⁻² 평탄 · 벡터 판독) 이 kato2018 옴 한계 반응대 모형의 전제다.

> ⭐ **2026-10-09 추가 — [Miss26] σ(ε) 두 영역: ε > 0.17–0.2 = 계면 접촉 지배 · ε < 0.17 = 공극 지배 (MWBH σ₀(1 − ε)^1.5).**  (`papers/miss2026_insitu_conductivity_porosity_pressure_compaction.md` §3-5 · §7-4 · §7-5 — 단일상 펠릿)
> - µc-Li₅.₅PS₄.₅Cl₁.₅ σ_ion 데이터 / MWBH = 0.24 (10 MPa, ε 0.30) → 0.99 (100 MPa, ε 0.16) → 1.01–1.06 (≥150 MPa) · NMC622 σ_e 0.19 (50) → 0.95 (300) → 1.10 (400) [판독 + 재계산].  수송 tortuosity (tau2 = φ·σ₀/σ, σ₀ = 적합 4.1 — 독립 측정 아님): 5.0 → 1.1 → ≈1.0 — ⛔ 우리 복합체 tau2 와 같은 표 금지.
> - 우리 대응: 고공극 = DEM 접촉망 Holm 협착 · 저공극 = 계면 저항 0 인 복셀 CONTACT_FREE 가지가 근사로 맞는 영역 (치밀 **순수** SE 한정).  ⛔ 그 배수 (≈4) 를 `R_brug_over_full` 4.04 / 6.69 와 나란히 놓지 않는다 (`SELF-24` · `L2-07`).  복합체 SE 는 AM 에 가려 300 MPa 에서도 접촉 지배 영역에 남을 수 있다 — 이 논문으로는 미판정.
> - σ₀ 규약: 우리 σ_grain 3.0 출처 [Cronau] 는 ex situ 두께 — 같은 그룹 [Miss26] Fig. 3b 가 그 규약의 σ 편향을 −22 % (10 MPa) … +6.5 % (400 MPa) 로 실측 · 펠릿 평탄 안 잔류 공극 벌점 6–30 % (MWBH, 공극 상태 의존) → `CL-91` 재해석 입력 (결정 = 1저자).

> ⛔⭐⭐ **2026-09-25 추가 — [Cronau] SI 정독: 우리 `σ_grain = 3.0` 은 *펠릿·고적층압* 값이다 (단결정 아님).**
> (`papers/cronau2021_stack_pressure_ionic_conductivity.md` §S · §9-6; 값은 전부 **digitized**, SI 텍스트엔 σ 숫자가 없다)
> - ⚠ **바로 아래 [Cronau22] 블록(같은 날)과의 관계** — 그 블록의 **사실 판정은 그대로 옳다** (2022 논문엔 Li₆PS₅Cl·단결정 측정이 0,
>   "about 3 mS/cm" 은 무인용 서론 문장).  그러나 거기서 이끈 결론 *"σ_grain 3.0 = project-adopted, no direct literature source"*
>   (작업 브랜치 `se_material.py` 09-25 라벨) 은 **2021 SI 를 보기 전** 결론이다 → 1차 출처는 **[Cronau] 2021 SI Fig. S2c** 로 선다
>   (라벨은 "µC 펠릿 고적층압 평탄의 하단").  2022 의 무인용 "about 3" 이 같은 그룹 2021 SI 수치와 맞는 것은 **우리 추정의 연결**이다 (인용 없음).
>   ★ **교차 판독 일치**: [Cronau22] 카드가 읽은 µc-LPSC+ 무처리 **≈3.97 mS/cm** (394 MPa 제작 · 98 MPa 적층) ↔ 이 SI Fig. S2d
>   µC-Li₅.₅PS₄.₅Cl₁.₅ (389.30 MPa 제작 · ~97 MPa 적층) **3.97** — 두 논문·두 판독이 같은 조건에서 맞는다.  gc 는 2.50 (2022, stated) ↔
>   1.97 (2021 S1f) 로 **안 맞는다** — 두 해의 gc 합성 조건 대조는 미실행.
> - **출처가 섰다**: SI Fig. S2c **µC-Li₆PS₅Cl** 이 적층압 ≥146 MPa 에서 **2.88–3.46 mS/cm** (Table S1 신뢰조건 곡선 3.06–3.23,
>   "적층압 = 제작압" 끝점 3.04 / 3.39 / 3.06) → 3.0 은 그 **하단**.  옛 판정 *"Li₆PS₅Cl 미측정 · 3.0 은 논문에 없음"* 은 **본문만 본 것**이라 철회.
> - **그러나 양이 다르다 (유형 B)**: 소결되지 않은 µC 압분체를 **적층압 하에서** 잰 총 σ — 입계·결정립 접촉저항과 잔류기공이 **값 안에** 있다.
>   ⇒ ① STEP3 복셀 σ_ion 의 *"CONTACT_FREE = 상한"* 해석은 **한 방향이 아니다** — 입력이 이미 순수-SE 펠릿의 입계를 lumping 하고
>   (CL-47 σ_VGCF 와 같은 인식론), 동시에 펠릿 기공 벌점을 복합체 기공 위에 **이중계상**할 수 있다 (크기 n/a).  stoic-knuth CLAUDE.md §CL-81
>   의 *"먹이는 σ 도 Cronau 단결정 grain-interior 다 (펠릿 아님)"* 는 이 SI 와 **정면으로 어긋난다** → 원장 `SELF-51` 에서 판단할 것.
>   ② 아래 Luan 절의 *"펠릿 밴드 1.0–2.0 < Cronau 단결정 3.0 = GB 서열 ✓"* 는 **전제를 잃는다** (그 자리에 ⛔ 표시).
>   ③ 같은 파일의 다른 표기 — Doux 2020 줄의 *"우리 채택 3.0(단결정-라벨)"*, Lee 2025 줄의 *"Cronau 단결정 3.0"*, Cl-rich 분리막
>   (Li₅.₄PS₄.₄Cl₁.₆) 줄의 *"Cronau(3.0 단결정)"* — 도 **같은 라벨 오류**다: 값은 그대로, 라벨만 "µC 펠릿·고적층압".
>   (덧: 그 Cl-rich 줄의 DERIVED 4.3–5.4 mS/cm 옆에 [Cronau] SI 의 **µC-Li₅.₅PS₄.₅Cl₁.₅ 3.85–4.68** (S2d) 이 같은 자릿수로 선다 — 조성 근접, 시료 무관.)
> - **운전 조건에서는 3.0 이 아니다**: 같은 µC-LPSCl 이 적층압 ~49 / ~68 MPa 에서 **1.70–2.43 / 2.02–2.60** (자기 평탄의 53–88 %);
>   Table S1 은 µC 의 신뢰 적층압을 **250 MPa** 로 둔다.  우리 구조(300 MPa **하중 하**)는 "적층압 = 제작압" 끝점과 맞지만,
>   *"운전 σ_ion"* 문장에 3.0 을 쓰면 µC 급 SE 기준 **+15…+76 %** 높은 쪽이다.
> - **클래스가 가장 큰 손잡이**: 같은 실험실·같은 조성에서 **GC 0.70–1.05 ↔ µC 2.9–3.5 (×3.1–4.0)** — 우리 SE 의 결정도를 모르면
>   σ_grain 불확실도는 입도·라벨보다 크다.
> - ✅ **안전한 것**: SE 가 유일한 이온 전도상이면 σ_ion ∝ σ_grain (선형) → **같은 SE 구조끼리의 σ_ion 비는 불변**, 절대값만 움직인다.

> ⭐⭐ **2026-09-25 추가 — [Cronau22]: 우리 σ_ionic 재료 prefactor `σ_grain · Cronau(r_SE)` 의 "Cronau" 는 이 논문의 값이 아니다 (원장 SELF-51 원문 대조).**
> (`papers/cronau2022_wet_milling_particle_size_ionic_conductivity.md` §0·§7; ⚠ **측정 재료 Li₅.₅PS₄.₅Cl₁.₅ · 펠릿 EIS @ 98 MPa stack · 측정 온도 미기재 · 실험 전용**)
> - **`σ_grain = 3.0`**: 논문 속 "about 3 mS/cm" 는 서론 p.1 의 **무인용** 일반 서술 (인접 `[4–10]` 은 앞 문장 인용). Li₆PS₅Cl·단결정 측정 **0** ⇒ 작업 브랜치 `se_material.py` 의 09-25 정정 라벨 (*"project-adopted, no direct literature source"*) 이 맞다.
> - **`Cronau(r_SE)` 구간값 (1.00 / 0.90 / 0.65 / 0.33 @ r 0.5 / 0.3 / 0.1 / 0.03 µm)**: **전부 이 논문 밖** — σ 는 **밀링 시간**의 함수로만 있고 최소 입경 d ≈ 1.0 µm (r ≈ 0.5). 0.33 은 p.2 문헌 요약 *"LWM > 40 h → ≈ 1/3"* `[20,25]` (시간 서술, 입경 없음) 을 입경 축에 옮긴 것으로 보인다 (추정). 자체 50 h 값은 **0.14**.
> - **"입경 자체" 가 아니다 (자체 데이터, digitized)**: 4 h 고정 볼 크기 스윕 — 입경 1.0 / 1.6 / (Ø≈20 µm 덩어리) µm ↔ σ 1.38 / 1.41 / 1.51; 4 h → 50 h — 입경 ≈1.0 → 0.9 µm (λ 역산) ↔ σ 1.52 → 0.39. + **`schlautmann2023_se_particle_size_composite_transport`** 순수 LPSCl D50vol 4–40 µm σ **평평** ⇒ 변수는 **밀링 손상** (저자: 부분 비정질화).
> - **frame[5]**: 이 입력은 DEM σ_ionic 폼 (`σ_grain · Cronau(r_SE)`) 과 STEP3 복셀 (`σ_grain` 만, `step3_sigma.py:76`) 이 **공유**한다 — 라벨 정정은 두 솔버의 출처 표기에 다 걸리지만 **값은 불변** (검증도 반증도 아님).
> - ⚠ 적당한 밀링의 펠릿 σ 손실이 정본 세 편에서 **×0.69–0.75** 로 모인다 (Cronau22 2 h · `minnmann2021_jes_charge_transport_bottlenecks` 10 h wet-mill · `lee2025_corolling_dryprocess_lpscl_ptfe` 볼밀) — 우리 r = 0.5 µm 계수 **1.00** 과는 **다른 축** (펠릿 공정 이력 vs grain-interior 규약) 이라 직접 교정 근거가 아니다. 쓰려면 r 의 함수가 아닌 **별도 "공정 이력" 인자**로 (σ_ionic 폼 동결 규약과 충돌 → **1저자 판단**).
> - ✅ 2026-09-26 — 위 "(추정)" 의 `[20]` 쪽 원문은 바로 아래 **[Shi20] SI** 블록에서 열었다: "1/3" 은 **있고 (×0.36)**, 그 점은 **d̄ 1.5 µm** 다.

> ⭐⭐ **2026-09-26 추가 — [Shi20] SI: Cronau22 가 옮긴 "LWM > 40 h → ≈1/3" 의 1차 근거 — 값은 재현되지만 입경 축의 값이 아니다 (원장 SELF-51).**
> (`papers/shi2019_high_am_loading_particle_size_assb.md` §S.4 · SI Table S3; ⚠ **LPS 유리 75Li₂S–25P₂S₅ (argyrodite 아님) · 펠릿 EIS (In 차단) · 성형압·온도·반복 미기재 · 4 점**)
> - **SI Table S3 (SI-stated)**: 습식 밀링 8 µm (SPEX · 5 mm · heptane · 0.5 h) **0.32** · 5 µm (SPEX · 3 mm · heptane · 1.5 h) **0.24** · 3 µm (PM200 · 3+1 mm · heptane+dibutyl ether · 15 h) **0.22** ·
>   1.5 µm (PM200 · 1 mm · heptane+DBE · **40 h**) **0.14 mS/cm**; 밀링 전 bulk (SPEX 건식 200 min 합성) **0.39** (본문 p.3) ⇒ 40 h = **×0.36 ≈ 1/3** (derived). `[25]` Minnmann21 은 10 h ×0.75 라 "1/3" 의 몫은 Shi 다.
> - **그러나** ① 그 점의 입경은 **d̄ ≈ 1.5 µm (r 0.75 µm)** — `Cronau(r_SE)` 가 0.33 을 둔 r ≤ 30 nm 와 25× 다르고, 우리 계수는 r 0.75 µm 에서 **1.00** ② 입경 · 시간 · 밀 · 볼 · 용매가 **함께** 바뀐 4 점이라 입경 효과를 떼어낼 수 없다
>   ③ 저자 귀속 = *"likely … increased grain boundary (or particle boundary) resistance, … worsened by any residual solvent"* — 재료가 처음부터 **비정질 유리**라 비정질화 기전은 설 자리가 없다.
> - ⇒ `Cronau(r_SE)` 의 **"1/3 → r ≤ 30 nm"** 배치는 **Shi 에도 Cronau22 에도 근거가 없다** (위 블록 "(추정)" 에 대한 답 — 계보는 확인, 배치는 무근거). 작업 브랜치 docstring 의
>   *"Cronau 2022's 1/3 reduction … primarily affecting D50 < 0.3 μm"* · *"r_SE ≤ 30 nm → 0.33 (Cronau extreme-milling limit)"* 는 두 원문 어디에도 없다 → **인용 금지 후보**.
> - **공정 이력 벌점의 세 동료값** (재료 · 밀 · 기준점이 달라 **한 곡선 금지**): Shi LPS 유리 ×0.36–0.82 (vs 밀링 전) · Cronau22 gc-Li₅.₅PS₄.₅Cl₁.₅ LWM 50 h ×0.14 (vs untreated) · Minnmann21 LPSCl 10 h ×0.75.
>   공통 결론 = **입경 함수가 아니라 공정 변수 함수** (위 블록 마지막 줄과 같은 결론을 두 번째 원문으로 굳힌다).
> - **부수 소득 — 같은 LIGGGHTS 의 real-E 입력 (SI "Table 1")**: E_SE **18.5** · E_AM **177.5 GPa (무연화)** · ν 0.3 · ρ 1.87 / 4.85 · σ_y 2 / 12.6 GPa — "σ_y" 는 실제로는 **나노압입 경도** (AM 값 = `xu2017_nmc532_nanoindentation_modulus_hardness_toughness` 의
>   소결 NMC532 **펠릿** E · H 와 동일; Shi 의 `[2]` EML 2016 귀속은 오귀속 공산). μ · COR 미공개 · **DEM porosity 미보고** · 압밀은 **정압 유지** (우리 변위정지와 다름) ⇒ 우리 18× 연화 (frame[2]) 의 **대척점 선례**.

> ⭐⭐ **2026-09-25 추가 — [Ketter25RN]: 같은 계열 복합양극(NCM83–LPSCl)의 σ_ion·σ_e·κ 를 *실험과 voxel 저항망으로 모두* 낸 편 — 그리고 우리 `κ_SE = 0.7` 의 출처 오귀속을 드러낸 원문.**
> (`papers/ketter2025_resistor_network_models_predict_transport_properties.md` §0·§3·§7; ⚠ **무탄소 · LPSCl ~20 µm ≫ NCM83 ~2 µm (우리와 크기 계층 반대) · 펠릿 공극 12–29 % · 전기 셀 밀도 n/a**)
> - **κ_SE 판정 (SELF-51)**: 이 논문의 LPSCl 은 **0.32 ± 0.02**, NCM83 은 **0.71 ± 0.04 W m⁻¹ K⁻¹** (25 °C, LFA, 다공 펠릿) ⇒ 우리 코드의 `0.7 "LPSCl (Ketter 2025)"` 는 **NCM83 값의 오귀속**이다.
>   이 논문이 **치밀 LPSCl 상**으로 넣은 값은 **0.66 (Böger 2023 — 미확인)** 이라, 우리 규약(치밀 고체상)에서 0.7 은 *값으로는* 그 근방이다. 치밀 규약에서 0.32 로 바꾸면 기공·접촉을 이중계상한다 — 그런데 **위 [Cronau] 블록(2021 SI 판정)대로 σ_grain 3.0 은 펠릿 규약**이다 ⇒ SE 의 σ·κ 입력이 **서로 다른 규약**에 서 있다 (통일이 먼저, 카드 §0 선택지 D).
> - **같은 층위 = 우리 STEP3, DEM 접촉망이 아니다**: voxel 중심 노드 · 면 링크 조화평균 · **접촉 협착 없음** · 기공 상 없음 — 대신 순수상 **펠릿값을 lumping** (우리 E_eff 연화·VGCF 분말값과 같은 인식론).
>   ⇒ 모델끼리의 일치는 독립 검증이 못 된다. 쓸모는 **실험**이다: σ 6 점 + **κ 6 점 (정본 litdb 최초의 NCM–LPSCl 복합체 κ 실측)**.
> - **살아 있는 관측 ① (고-CAM 이온 붕괴)**: RN 은 φ_NCM 60 / 80 % 에서 σ_ion 을 **10.7–12.6× / 47–58×** 과대 예측한다 (Source Data). 우리 생산 조성(82:18 wt% ≈ 64 vol%, Ketter 밀도 환산)이 **바로 그 구간**이다 —
>   단 그들 SE 가 ~20 µm 라 문턱이 우리보다 이르다 (Bazzoun 0.065 vs Ketter 0.0093–0.0108 mS cm⁻¹ @ CAM ≈ 60 vol% — `derived(ours)`, SE 크기·첨가제·압력이 다름, 추세만).
> - **살아 있는 관측 ② (Kapitza "상한" 의 크기)**: 계면열저항 없는 voxel RN 은 복합체 κ 를 **+4 ~ +22 %** 과대 · ITR 2 × 10⁻⁶ m² K W⁻¹ 로 40 % 까지 맞고 60 / 80 % 는 +10 / +18 % 가 남는다.
>   ⇒ 우리 STEP3 κ 의 *"Kapitza 계면 열저항 무시 → 상한"* 라벨에 붙일 수 있는 **외부 크기 선례** (해상도·조성 다름 — 방향·자릿수만).
> - ★ **CL-81 에 주는 것**: 그들의 Eq. S3 `(0.5/κ_a + 0.5/κ_b + R_int/dx)⁻¹` 이 **면 직렬 계면항** — 바로 아래 [Islam26] 블록이 요구한 "면(face) 컨덕턴스 형" 의 출판·실험 검증된 구현이다.
>   ⚠ 값 2 × 10⁻⁶ 은 **해상도에 묶인 적합 상수** (NCM 입자 = voxel 1 개라 계면 면적밀도가 dx 로 정해지고, 60³ 에서 효과가 약해진다) — **형식만 가져오고 값은 옮기지 않는다.** 전하 채널에는 그들도 R_int 를 쓰지 않았다.
> - ⚠ 이 절 제목의 *"σ_e/σ_thermal 은 우리만"* 은 [Ketter25RN] 앞에서 **성립하지 않는다** — 같은 코드로 σ_ion·σ_e·κ 를 내고 셋 다 실험과 대조했다. 남는 우리 고유는 **접촉망(Holm·Stage-E) 위의 삼중항**과 **DEM/MPM 이 만든 미세구조**다.
> - σ_AM: 그들의 NCM83 σ_e **5.22 mS cm⁻¹** (냉간가압 펠릿, DC, 25 °C) + `wang2018_…` NMC811 **4.1** (SPS 치밀, 20 °C) — 원문 앵커 둘 다 우리 DEM `σ_AM = 50` 의 약 1/10.

> ⭐⭐ **2026-09-26 추가 — [Boger23Th] (SI 만): 우리 `κ_SE = 0.7` 의 출처가 실물로 섰다 — 그리고 α ≈ 3 이라는 *공극 벌점* 이 우리 κ 솔버의 새 검증 표적이 된다.**
> (`papers/boger2023_thermal_conductivity_argyrodite_lgps.md` §0 · §3 · §7; ⚠ **본문 미확인** · 순수 SE 펠릿 (복합체 아님) · 상용 LPSCl · 펠릿 **15 min 소결** · c_p 는 **DFT 계산값** · digitized 는 TREND 전용)
> - **κ_SE 판정 (SELF-51 후속)**: 상용 Li₆PS₅Cl 펠릿 6개 (φ 0.755–0.909) 의 LFA 를 Bruggeman `κ_eff = κ_SE φ^α` 로 치밀 외삽 → **0.71 ± 0.04 (173 K) · 0.65 ± 0.05 W m⁻¹ K⁻¹ (523 K)** (SI `Figs. S10–S11` 그림 안 주석).
>   실온 값은 SI 에 숫자로 없다 — `Fig. S12` D_SE 0.34 × c_p 1.02 × ρ 1.86 으로 **0.646 ± 0.038** (DERIVED). 위 [Ketter25RN] 블록의 **"0.66 (Böger — 미확인)"** 은 SI 에 **없는 숫자**지만,
>   Ketter SD 의 Böger 6점이 SI 로 **0.3 % 안에서 재현**되고 로그-선형 재적합이 **0.661** 을 준다 ⇒ **실온 치밀 외삽값**으로 읽힌다 (추론). **우리 0.7 = 치밀 고체상 규약에서 방어 (오차 안)** — 라벨만 바꾼다.
> - **양의 종류 = 우리 두 솔버의 고체상 입력과 같은 규약**: 공극은 복셀(STEP3)·접촉망(DEM)이 따로 가진다 → 펠릿값(Ketter 0.32 · Böger φ 0.88 의 0.44)을 넣으면 **공극 벌점 이중계상**.
>   ⚠ 단 **소결 펠릿의 외삽**이라 냉간압밀 복합전극의 SE 목(neck) 상태보다 좋을 수 있다 — 같은 그룹 냉간·등방 500 MPa 펠릿(Ketter)은 같은 φ 에서 **0.74×**, 그 점을 Böger α 로 되돌리면 **0.46–0.49** (DERIVED, 가정 의존).
> - ★ **새 검증 표적 (frame[4]) — 공극 지수 α**: LPSCl **α 2.7–3.2** (173–523 K; 실온 ≈ 2.9 digitized), 5종 2.1–3.2 — **이상 구형(1.5)보다 가파르다**. 우리 두 솔버는 α 를 입력하지 않고 미세구조에서 **창발**시킨다 ⇒
>   **순수-SE 침대 κ_eff/κ_SE vs φ** 를 풀어 멱지수를 적합하면 실험과 바로 대조된다. STEP3 (Holm 항 0 = `CL-81` CONTACT_FREE) 는 **더 작은 α → κ 과대**가 **예상**된다 (φ 0.9 에서 0.9^1.5/0.9^2.9 ≈ **1.16×**, 추론) —
>   그 차가 **열 채널의 협착/목 결손 크기** = CL-81 이온 채널 논의의 **열 채널판**이다. 위 [Ketter25RN] 의 *"Kapitza 무시 → +4 ~ +22 % 과대"* (복합체) 와 방향이 같다. ⬜ 미실행.
> - **K_PORE_THERMAL = 0 의 오차 한계** (DERIVED, SI 식 8 을 α 2.9 로 풀어): Ar(0.017) 기공 기여 φ 0.85–0.90 에서 **+2.4–4 %**, N₂·공기(0.026) +3.6–6 % — 우리 0 가정은 κ_eff 를 **수 % 과소** (다공일수록 커짐).
>   SI `Fig. S6` 의 *"기공 기체 영향 작음"* 은 α = 1.5 에서만 보인 결론이다.
> - **κ(T)**: κ_SE 가 173 → 523 K 에서 LPSCl −8 % · Br +24 % · I +41 % (1/T 포논 기체면 −67 %) ⇒ 우리 **상수 κ_SE** 가정이 지지되고, selftest 의 *"no κ(T) anchor"* 는 **앵커 있음(평평)** 으로 바꿀 수 있다.
> - **이온 열전도 무시 정당**: κ_i ≤ 0.012 W m⁻¹ K⁻¹ (최고 온도 상한) · 실온 4 × 10⁻⁵ (SI Section S5).
> - ⚠ **SE σ(펠릿)·κ(치밀) 규약 어긋남은 그대로다** — 이 SI 는 열 채널의 크기만 준다 (φ 0.88 펠릿/치밀 = φ^α **0.66–0.71**). 이 논문 자신의 σ 도 **펠릿 total** (같은 상용 LPSCl, 370 MPa, σ₂₉₈ ≈ 2.5 mS cm⁻¹ digitized) 이고
>   σ(φ) 계열이 없어 **σ 의 치밀 배율은 n/a** — 열의 α 를 이온에 옮기지 말 것 (입계 이온 저항 ≠ 열 경계저항). 규약 통일은 1저자 결정 (ketter 카드 선택지 D).

> ⭐⭐ **2026-09-22 추가 — [Islam26]: 연속체 임피던스 모델이 우리 CL-81 결손(계면항)을 *상(phase)으로* 넣었다가 0 을 얻었다.**
> (`papers/islam2026_microstructure_resolved_impedance_lpscl_symmetric_cell.md` §6·§7·§10; ⚠ **Li/Li₆PS₅Cl/Li 대칭셀 · 2D · 시뮬 전용(실험 0) · manuscript(DOI 없음)**)
> - **같은 층위**: phase map(grain/GB/pore/SEI) 에 상별 σ 를 주고 COMSOL 옴 전도를 푼다 = 우리 STEP3 복셀 FV 와 동형 — 즉 **`CONTACT_FREE` 가지의 연속체판**
>   (접촉 단위 Holm 항 없음). σ_SE 입력 **3.19 mS/cm** = 우리 σ_grain 3.0 급(단결정, Zhao 2022) — 펠릿 1.02(Bazzoun)·1.6(Kim 2025) 이 아니다.
> - **살아 있는 관측 ① (neck = 협착)**: ~20 % 기공 시료를 소결 진행시키면 **기공률은 0.20 → 0.22 로 늘면서** 고주파 절편이 **40.0 → 34.5 Ω cm² (−14 %, digitized)**
>   — 입자 간 neck 성장이 R 을 정한다 = 우리 Holm `R = 1/(2σa)` 의 `a` 가 커지는 것의 연속체 관측. **방향 교차검증(frame[4]), 값 아님.**
> - **살아 있는 관측 ② (기공 → 계면 접촉)**: 12/20 % 기공에서 고주파 절편 +48/+73 % (Bruggeman (1−ε)^1.5 예측의 1.23×) 이고 **호 폭(≈2 R_ct) 이 9.2 → 11.6/11.3 (+26 %)**
>   — 기공이 Li/SE 계면 접촉분율을 ≈0.8 로 깎는다는 뜻 (`derived(ours)`, TREND). 우리 `eis_drt_ica.py` 의 R_ct = RT/(F i₀ a_spec) 배선과 같은 방향.
> - ⛔ **"GB 는 minor" 인용 금지**: 그들은 GB 를 **두께 ≥ dx = 3.75 µm 의 상**으로 해상하고 σ_GB = 0.01 σ 를 줬는데 임피던스가 **단결정과 구별 불가**(둘 다 22.0→31.2 Ω cm²).
>   `derived(ours)`: GB 분율 3 % 가 연속 막이면 직렬 ASR ≈ f_GB·L/σ_GB ≈ **66 Ω cm²** 가 나와야 한다 ⇒ Fig 3c 의 임계화된 GB 맵이 **끊긴 선분**이라 전류가 우회한 것
>   = **표현 규약의 결론**이지 재료 성질이 아니다. 우리 랩 실측(Kim 2025: R_i,gb **25.6** vs R_i,bulk **9.3** Ω cm², 62 wt%) 이 정본이고 Cronau(r_SE) GB 인자는 그대로.
> - ★ **CL-81 에 주는 것**: "계면을 해상된 얇은 상으로 넣는다" 는 처방의 **실패 사례** — 격자가 GB(nm) 를 못 풀고 임계화가 망을 끊으면 항을 넣고도 0 이 된다.
>   ⇒ STEP3 에 계면 저항을 넣으려면 **SE–SE 면(face) 컨덕턴스 g = 2σa 형**(접촉망과 같은 층위) 이 격자-독립적이다. 해상-상 방식은 vox 0.4 → 0.15 µm 에서 원리적으로 불가.
> - **앵커 후보(Li 쪽 칸)**: i₀(Li|LPSCl) **4.97 mA/cm²** → R_ct 5.17 Ω cm²/계면, C_dl **0.22 F/m² = 22 µF/cm²**, f_ct ≈ 1.4 kHz (`derived`).
>   STEP4 half-cell 이 비워 둔 Li counter 과전압 칸. ⚠ i₀ "Exp" 출처 미기재 · C_dl 은 2차 인용([7]) → `rint_eis_anchors.csv` 등재 시 등급을 명시할 것 (pdf_verified 아님).
> - ⛔ 크기 전이 금지 3중: 2D·실현 1개·시드 0 · 입자 반경 60 µm(실 LPSCl D50 1.5 µm 의 40 배 = 스케일 카툰) · SEI 존 150 µm(저자 명시 "exaggerated"; 586–599 Ω cm² 는 시연값).

> ⭐⭐ **2026-09-29 추가 — [Hamann26]: 실구조(FIB-SEM) 복셀 + 비선형 BV 로 "전류분포 → 위험" 을 읽는 방법 — 값이 아니라 항등식 셋을 가져온다.**
> (`papers/hamann2026_llzo_bilayer_porosity_asr_dendrite_ccd.md` §6·§7·§9·§13; ⚠ **산화물 LLZO · Li 금속 음극 대칭셀 · 정상/균일상태 · 시뮬 전용(이 이중층의 CCD 실측 대조 0) · 복셀 크기 미기재 · 기공률당 실구조 1 개**)
> - **같은 층위**: 소결 LLZO 복셀(σ 5 × 10⁻⁴ S cm⁻¹ 상수, 입계는 펠릿값 안) + LLZO/Li 면마다 BV = 우리 STEP3(`CONTACT_FREE`) + STEP4(면 BV) 와 동형. J₀₀ 를 **소신호 ASR_polar = RT/(J₀₀F)** 로 정의 = 우리 `R_ct = RT/(F i₀ A)` 배선과 같은 정의.
>   우리 STEP4 기본 i₀ 2 A m⁻²("v1 훅", 보정값 아님) = 접촉면적당 **128.5 Ω cm²** — 그들 스윕(0–100 Ω cm²)의 상단 (`derived(ours)`).
> - ★★ **항등식 ① 소산전력 분할 = 계면별 ASR** (식 8 · Fig S10): `ASR_k = P_k A/I²`. 우리 STEP4 `Q_ohm(e/i) · Q_ct · Q_film` 에 그대로 곱하면 **새 계산 없이** 전자망 · 이온망 · 전하이동 · 필름 ASR 표가 나온다.
>   ⚠ 우리 셀은 OCP 가 있으므로 **소산항만** (가역항 Σ I·U · Q_rev 제외) — 그들 대칭셀은 U = 0 이라 구분이 필요 없었다.
> - ★★ **항등식 ② 경계 슬라이스 평균 전류 ≈ f_ion(z) · J / φ_solid(z)**: ASR_polar 100 Ω cm² 에서 Fig 5 판독 1.33 / 1.6 / 2.35 vs J/(1−ε) **1.35 / 1.61 / 2.27** (`derived(ours)`, TREND).
>   ⇒ ASR_polar 효과는 f_ion ≤ 1 로 **포화**, 기공률은 1/(1−ε) 로 **발산** — 저자의 "ASR_polar 가 주 손잡이(이론상 상한 없음)" 는 이 지표에서 성립하지 않는다.
>   우리 쪽: SE 전류 · Joule 핫스팟을 `J/φ_SE(z)` 로 먼저 나누면 **면적 효과 ↔ 진짜 협착**이 갈린다 · 층상(Phase 5) · graded-z 경계에서 SE 평균 전류가 **φ₁/φ₂ 배** 뛴다는 사전 예측이 선다.
> - ★ **항등식 ③ g_ij (SI 식 S42)** = 계면 저항이 있는 면 컨덕턴스의 직렬식 `1/g = (Δr/2)/σ₁ + (Δr/2)/σ₂ + ASR_int` — 바로 위 [Islam26] 블록이 "면 컨덕턴스 g 형이 격자-독립적" 이라 적은 처방의
>   **출판된 이산식**. STEP3 계면항 민감도 팔의 구현 근거 (값 앵커 없음 → 스윕만, §F1).
> - ⛔ **CCD 값 인용 금지 (문턱 라벨 불일치)**: 평면 CCD 129 / 43 / 13 Ω cm² (1 / 3 / 10 mA cm⁻²) 는 α 0.5 · 298.15 K 단일 BV 로 **84.8 mV(1.0 µm 결함)** 에서 소수점까지 재현되고,
>   본문 · Fig 4 캡션이 붙인 134.1 mV(0.4 µm) 면 347 / 116 / 35 여야 한다 (`derived(ours)`). 다공 7.9 mA cm⁻² · 63 Ω cm² 도 판독상 84.8 mV 쪽 — 수치가 라벨보다 **보수적**이다.
> - ⛔ 전이 금지: LLZO 문턱 84.8–134.1 mV (LPSCl 은 같은 Porz 사슬로 **≈12 mV**, `song2025`) · "기공" = Li 가 찬 기능 공간(우리 죽은 부피와 반대) ·
>   "다공 미세구조는 총 ASR 무영향" = 이상 전자도체(Li) 우회의 결과 (우리 양극은 전자상도 저항) · 최대값 통계 (복셀 크기 미기재 → 모서리 특이성의 격자 수렴 미검증).


> ⭐⭐ **2026-09-11 추가 — [Xu23]: τ 가 갈리는 두 번째 축은 "측정 경로"가 아니라 "전도상 정의"다.**
> (`papers/xu2023_realistic_am_shape_cgmd_calendering.md` §6-A; ⚠ **액체계 LIB · pore 전도** — 위상 반대, 대조용)
> 바로 아래 [Ngandjong21] 블록은 *"같은 구조, 두 측정 경로(GeoDict Fick ↔ EIS-TLM)가 11–33 % 발산"* 이었다.
> 후속편에는 **EIS 가 아예 없고 τ 솔버도 TauFactor 하나**인데, **같은 종류의 발산이 다른 축에서** 나온다:
>
> | 규약 | 어디 | 94:6 τ (digitized) |
> |---|---|---|
> | **CBD = 전도상** (pore ∪ CBD) | Fig 3B | por 46.81 → **1.599** · 39.90 → 1.699 · 32.25 → **1.950** |
> | **CBD = 고체(막는 상)** | Fig S7 | por 49.31 → **2.689** · 43.01 → 3.337 · 35.48 → **6.255** |
> | 비 (`derived(ours)`, 비슷한 porosity 끼리) | | **≈1.68× (por ~47–49) → ≈3.2× (por ~32–35)** |
>
> ★ **논문 자신이 브래킷이라고 적는다**: *"the true tortuosity factor value of the electrode **should be in
> between**, due to the fact that the volume of the CBD contains 50 % of the nanopores."*
> ⇒ **두 편을 합치면 "τ 는 (i) 측정 경로와 (ii) 전도상 정의, 두 겹에서 갈린다"** 이고, 그 두 겹이 우리 축의
> **CONTACT_FREE 상한 문제**와 **첨가제 상(PTFE/SDCP) 이온-절연 규약 문제**에 각각 대응한다.
> ⇒ 우리 **τ_Laplace ↔ τ_Dijkstra 병기**와 **σ_ion 절대값에 "협착 미포함" 병기** 규약의 외부 정당화.
> ⚠ **정량 전이 금지**: 두 그림의 porosity 정의가 같다고 논문이 말하지 않는다.
>
> ★ **그리고 새 축 하나 — 형상을 풀면 같은 porosity 에서 τ 가 올라간다** (Fig S7, 같은 조성·같은 CBD 1.3 µm):
> 실형상 (35.48, 6.255) (43.01, 3.337) (49.31, 2.689) (57.45, 2.050) vs 구 근사 (30.73, 3.177) (37.02, 2.421)
> (46.36, 1.770) (53.28, 1.700) ⇒ **동일 porosity 보간 대조(`derived(ours)`) = 1.55× (por 49.3) · 1.67× (43.0) ·
> 2.40× (35.5)** — **압밀할수록 벌어진다.**
> ⇒ 우리 축으로의 **부호 전이**: *"AM 을 구로 근사하면 그 사이를 지나는 상의 경로가 실제보다 곧게 나온다"*
> = **σ_ion(SE 망)을 과대평가하는 방향**.  ★ 그것이 **CONTACT_FREE 상한과 같은 부호**라 **두 결손이 겹친다.**
> ⛔ 크기 전이 금지 (LIB pore 전도 · AM 96 wt% 라 형상 효과 최대 · digitized).
>
> ⛔⛔ **그리고 이 논문의 τ 는 독립 검증이 아니다** — SI 가 **dilation–erosion 인자를 {1,2,3} 복셀 중 τ 의 XCT
> 값(2.65)에 가장 가까운 **2**(τ = 2.47)로 고르고 *"to process **all** the results"* 라고 적는다.
> ⇒ DL 3 편이 상속했다고 적은 *"τ 실험 검증"* 은 **자유 파라미터 1 개로 맞춘 값**이다.
> (porosity 검증은 dilation–erosion 이 부피보존이라 **유효**하다 — 둘을 같이 묶어 인용하지 말 것.)

> ⭐ **2026-09-11 추가 (2판 재판독) — [Ngandjong21]: 같은 구조, 두 τ 경로가 11–33 % 발산한다.**
> (`papers/ngandjong2021_dem_calendering_digital_twin.md` **rev2** §6-B)
> 논문은 τ_EIS 가 *"GeoDict 확산 방법론과 일치한다"* 고만 쓰는데, **수를 놓으면 정량 일치가 아니다**
> (τ_EIS 는 through-plane 이므로 τ_z 와 비교):
> | ε (%) | τ_EIS (stated, Table 3) | τ_z (digitized, Fig 5) | 비 |
> |---|---|---|---|
> | 41.6 | 1.3676 | 1.553 | **1.136** |
> | 31.5 | 1.3808 | 1.836 | **1.330** |
> | 27.2 | 1.7527 | 1.950 | **1.113** |
> ★ **크기보다 모양이 더 다르다**: τ_EIS 는 41.6 → 31.5 % 에서 **거의 평평(+1.0 %)** 하다가 27.2 % 로
> **+27.0 %** 점프하고, τ_z 는 **+18.2 % 후 +6.2 %** 로 **순서가 반대**다 ⇒ 두 경로는 *"압밀이 τ 를 올린다"*
> 에만 동의하고 **어디서 올리는지에 동의하지 않는다**.
> ⇒ 우리 **τ_Laplace ↔ τ_Dijkstra** 발산(한 케이스 3.53 vs 1.29, 협착 오버헤드 2.73×)의 **LIB 판 선례**이고,
> *"τ 는 단일 물성이 아니라 측정 경로가 정의의 일부"* 라는 우리 규율의 **외부 근거**로 인용 가능하다.
> ⚠ **소급 효과 — 바로 위 [Duquesnoy20] 의 "2.4–2.7배 과대" 는 τ_EIS 기준이다.**  같은 비교를
> **기하-확산 경로(τ_z = 1.836)** 로 하면 배수가 **1.8–2.1배**로 준다 ⇒ 그 문장을 인용할 때
> **어느 τ 경로 기준인지 반드시 병기할 것.**  (방향과 원인 진단은 바뀌지 않는다.)
> ⛔ **부호는 여전히 전이 불가** — 그들 전도상은 **공극**이라 압밀↑ → τ↑ → R_ion↑ (0.02595 → 0.04014 Ω m²,
> **+54.7 %**)이고, 우리는 **SE 고체 접촉망**이라 압밀↑ → σ_ionic↑ 이다.  **대조축으로만.**
> ⚠ 그들 **EIS 런은 σ_AM = 1 S/m 로 고정해 전자저항을 일부러 죽였다**(discharge 런의 5×10⁻³ S/m 와 **200배 차이**)
> ⇒ **Fig 6A 의 고주파 절편(≈1.2 / 1.0 / 0.7 ×10⁻³ Ω m², digitized)을 전자저항으로 인용 금지.**



> ⭐⭐ **2026-09-03 추가 — [Duquesnoy20]: 표현부피가 τ 를 2.4–2.7배 부풀린 *정량된* 사례.**
> **우리 CL-25(표현부피 원장)의 외부 쌍둥이이고, 우리가 이미 닫은 축이라 특히 값지다.**
> - 그들 격자는 **1 µm/voxel**, CBD 는 nm 급. **부피분율 자체는 카운트로 강제돼 정확**하다
>   (`GenStructure_.m:12` → `AddSurf3` 가 정확히 `φ_CBD·N_total` 복셀) — 이 점은 **우리보다 안전한 설계**다
>   (우리 SDCP 점-스탬프는 표현부피/참부피가 vox 0.4→0.15 에서 **4.311 → 1.866 → 1.090 → 0.238 = 18.1배
>   변동**했고 `--step3-sdcp-sphere-d` 로 **0.986** 에 착지시켜 닫았다, CL-25).
> - ⚠ **그러나 강제되는 그 목표가 "나노공극 47 % 를 포함한 CBD *domain*"** 이다: `ML__gap.m:6` 의 주석 없는
>   매직넘버 `ρ_AM = 4.65 / ρ_CBD = 0.95 g/cm³`. 출처는 **논문·SI 어디에도 없고**, 같은 그룹의
>   `ngandjong2021_dem_calendering_digital_twin` 에만 있다(stated: dense CBD **1.81**, 압축 CBD 입자 **0.95**,
>   FIB-SEM 내부공극 **≈47 %**). ⇒ **전달축 표현부피비 ≈ ×1.9** — 전해질로 채워졌어야 할 나노공극이
>   불투과 고체로 그려진다(ε_cal 33 %·94:6 에서 모델 전해질 부피가 **상대 23 % 부족**, `derived(ours)`).
>   ★ 저자들은 이것을 **정성적으로만** 인정한다(본문 p.6, τ_liq 에 한해 *"does not take into account the
>   microporosity of the CBD phase"*) — **크기를 정량하지 않고**, ρ_CBD 매직넘버를 문서화하지 않으며,
>   부호 주장("τ_liq 가 더 오른다")은 **매크로공극 τ 기준**이라 자매논문(나노공극 포함 τ_z 1.55–1.95)과 정의가 다르다.
> - ⚠ **1 µm 최소 특징크기 → film 끝이 원리적으로 막힌다**: 1-복셀 껍질로 덮을 수 있는 고체표면 상한이
>   **23.9–65.8 %(중앙 39.0 %)** 다(그들의 `active_surface`·`porosity_cal` 컬럼으로 내가 산출, n=440).
>   같은 부피가 실물 **150 nm** 막이면 **6.7배**, **50 nm** 면 **20배** 넓게 덮는다.
> - ⚠⚠ **우리 규칙 `d_h/dx ≳ 3.5` 로 재면 그들은 `d_h/dx ≈ 1.00–1.03`** (880행 전부, 그들 컬럼 사용).
>   포화 수준이라 porosity·조성이 바뀌어도 d_h 가 **안 움직인다**. ⚠ 자기비판: 우리 3.5 는 **MPM 응력**
>   readout 으로 교정됐고 기전 부호도 반대(역학=협착 소실로 σ 과소 / τ=목 끊김으로 τ 과대) ⇒ **증명된 문턱이
>   아니라 자릿수 경고**로만 옮긴다. 그런데 ↓ 가 독립적으로 같은 답을 준다.
> - ★★ **독립 교차검증 (frame[4])**: 같은 그룹·같은 소재·같은 porosity 에서
>   **이 논문 τ = 3.30–3.77**(AM96, ε_cal 31–33 %, CSV stated) vs **Ngandjong 2021 실측 EIS-TLM τ = 1.3808**
>   (ε = 31.5 %, stated) ⇒ **2.4–2.7배 과대**. MacMullin `N_M = tliq/ε_cal` = **10–73**(전형 NMC 실측 10–25).
>   ⇒ **τ_liq · σ_eff · N_M 절대값 전이 금지, 추세만.**
> - ⚠⚠ **이온 위상이 우리와 반대다** — 그들 pore = 전해질 = 이온전도체이므로 **압축 = 이온 나쁨**,
>   우리 ASSB 는 **압축 = 이온 좋음**. Fig. 5A–D(τ_liq 가 압력에 **증가**)를 우리 σ_ion-vs-P 와 나란히 놓을 때
>   **부호를 반드시 병기**할 것. 그리고 그들은 **σ_e·k_thermal 을 아예 내지 않는다**(이온 τ 뿐) —
>   삼중항은 여전히 우리만 갖는다.
> - ⚠ **퍼콜레이션 판정이 파이프라인에 없다**: TauFactor 가 percolation fraction 을 돌려주는데 코드가
>   `.Tau` 만 읽고 버린다. 그들의 `%CC-AM`/`%CC-CBD` 는 **z=1 슬라이스의 2-D 면적분율**이라
>   **우리 `electronic_active_fraction`(바닥 도달 연결성분 비율, `network_conductivity.py:1046-1052`) ·
>   `percolating_fraction` 과 대응하지 않는다** — 대응 상대는 우리 **STEP3 집전체 접촉 밴드**다.
- **★ Minnmann 2021 JES (NCM622+LPSCl, 우리 소재계, EIS-TLM 1차 측정)**: σ_ion,eff **0.17 mS/cm @ 42 vol% NCM**
  (= 우리 DEM σ_ionic 0.04–0.18 상단과 일치!), **τ_ion 2.07 (=√(τ²=4.3))**, σ_el,eff 0.56 (τ_el²=7.4).
  CAM vol% 25–61 스윕: **CAM↑→σ_ion↓ / τ_ion²↑(2.4→15.3)**, **σ_el↑ / τ_el²↓(120→4.3)**, 42 vol% 교차·최적.
  τ_el²=120 @25 vol% = **전자 percolation 실패**(= Park 2020 90 wt% / 우리 σ_e f_p 항). **size: fine SE →
  σ_ion,eff↑ (bulk 1.6→1.2 mS/cm로 오히려↓에도) = packing/τ 효과** — 우리 "size=PACKING not overlap" 정확 일치.
  Eq 4 τ²=σ_0·φ/σ_eff = **우리 τ_Laplace,eff 정의 동일**(단 그들 = constriction 미포함 → 우리 Stage-E가 그
  constriction 포함 → 보정 lever). bulk LPSCl 1.6 mS/cm = 또 하나의 bulk 앵커. → **우리 σ_ionic·τ 의 최강
  same-material 실험 절대 검증점.** (그들 42 vol% NCM → 우리 φ_SE≈58 vol% 매핑 후.)
- **★★ Schlautmann 2023 AEM (`schlautmann2023_se_particle_size_composite_transport`, 2026-09-23 추가) — Minnmann TLM 의 SE-입도판 · 무탄소 σ_e 밴드의 원문 · CL-81 전자판 실례**:
  - **무엇**: Li₆PS₅Cl(AMG) **D50vol 4/11/20/40 µm** × NCM811(Ni₀.₈₃, D50 3.4 µm) **70:30 wt%, 탄소·바인더 0**. 이온차단/전자차단 대칭셀 **T-type TLM + DC**, 25 °C, 성형 3 t, 측정 50 MPa. `Table S4`: σ_ion,eff **0.254/0.199/0.153/0.165** · σ_el,eff **0.301/0.257/0.311/0.406 mS cm⁻¹**. 순수 SE σ 는 **2.2 mS cm⁻¹ 로 입도 무관**(L 2.8).
  - **σ_ion (우리와 같은 방향)**: 작은 SE → σ_ion,eff↑, κ_ion↓ — 단 공극 **24.3 → 14.1 %** 가 같이 움직여 φ_SE 0.363 → 0.412(우리 산수)가 이득의 일부다. Bazzoun·Minnmann 에 이은 **세 번째 독립 "size = packing" 실측**. ⚠ 가장 고운 S 도 D50vol 4 µm — **우리 생산 r_SE 0.5 µm(⌀1.0)는 범위 밖**, Cronau 서브-µm 구간 미검정.
  - **σ_e (동료 논쟁의 답)**: "0.38–0.40 mS cm⁻¹" 은 본문 p. 6 의 S·XL 값이고 **무탄소** 복합체다. 탄소 포함 문헌(Lee 2025 34 · Kim 2024 38.6–65.2)은 두 자릿수 위 ⇒ **CL-46 의 비교군 선택(탄소 포함 문헌만)이 맞다.** ⚠ 본문 S "0.38" 은 `Table S4`(0.301)·`Fig. 6a` 와 불일치(`Fig. S14` DC 값).
  - **CL-38 방법 선례**: TLM 전자 레일 = `r_el,bulk + z_el,int(NCM–NCM R∥CPE)` (Eq. 2 `R_el = L(r_el,bulk + r_el,int)`), Eq. 1 의 DC 극한이 정확히 그 합(우리 검산)이고 `Fig. S14` 에서 **AC ≈ DC**. ⇒ *대칭셀 TLM 전자 레일은 입자 간 계면 요소를 담을 때만 관통 σ_e 와 같다.* **벌크/계면 몫은 미보고.**
  - **CL-81 전자판 실례**: 접촉저항 없는 GeoDict voxel 전도가 σ_el 을 실측의 **2.54/2.98/2.04/1.06×**(우리 산수) — 추세도 반대(시뮬은 작은 SE 에서 ↑, 실측은 평평). 저자는 NCM 간 저항을 **가정**. ⚠ 크기는 출처 없는 σ_CAM 5.2 mS cm⁻¹ 에 선형 비례. **이온 채널은 오히려 시뮬 < 실측(0.63–0.76×)** ⇒ 모델 미세구조 오차(PSD 폭 오입력·vol% 모순·600 nm)가 접촉항보다 크다 = sim/exp 비를 계면항 척도로 쓰면 안 된다.
  - **frame [5]**: 공극을 **실측에서 입력**하고 무작위 배치 + 겹침 3 % 까지 제거(역학 0, 강체 다면체) ⇒ 전달 절반만 있다. *"입도 → 공극 → σ"* 사슬을 입력 없이 푸는 것은 우리 DEM/MPM 쪽 부가가치.
- **★⭐(우리-랩) Kim·Kang·Park·Lee 2025 (NCM811+LPSCl, 실험 EIS-modified-TLM) — σ_ionic *3번째* TLM 앵커 + GB 분리 측정**:
  - **bulk σ_ion LPSCl = 1.6 mS/cm = Minnmann 1.6 정확히 일치** → 같은 소재 두 독립 측정 일치 = 우리 bulk 앵커
    스프레드 {Cronau 3.0, Lee 2.19, **이 논문 1.6 = Minnmann 1.6**, Bazzoun 1.02} 의 신뢰 보강 (절대 직접대조 금지).
    할라이드 LZC = **0.51 mS/cm**(LPSCl 의 ~1/3).
  - **R_ion 측정·분해 (대칭셀 LNO-coated, bulk+gb):** 62 wt% **34.9** / 72 **48.1** / 82 **19.0** Ω·cm² → **82 wt%
    최저 이온저항**(같은 분말질량 → CAM↑ → 부피↓ → thin·compact → 이온 percolation↑). → 우리 σ_ionic 직접 외부
    앵커 (⚠ wt% 62:37/72:27/82:17 → vol% → φ_SE 매핑 선행; 대략 62 wt% ≈ φ_SE 0.45–0.50, 82 wt% ≈ 0.25).
    ★ **단 "R_ion 이 깨끗이 분리된 셀"(대칭셀/uncoated)만** 쓸 것 — coated full-cell 은 R_ct 와 lumped (§5.5 Morasch — ⚠ 이 Morasch 는 **2021** JES 168 080519 (정본 카드 없음 · `morasch2018_…` 와 다른 논문 · 10-03 대조)
    R_int/R_i 교훈: 비 작으면 영역 겹침).
  - ★ **GB(입계) 를 *분리 측정* → 우리 Cronau(r_SE) GB 인자 정당화:** **R_i,gb ≈ R_i,bulk 또는 더 큼**(62: bulk
    9.3 vs gb 25.6; uncoated 82: bulk 59.7 vs gb 209.5) + **GB 가 온도에 더 민감**(62: gb 25.6→3.1 vs bulk 9.3→6.0
    over 30→60°C). → 우리가 σ_grain prefactor 에 럼핑한 Cronau GB 인자가 옳은 방향(입계가 이온수송 주 병목)임을
    *분리 측정*으로 확증. ★ 흡수 후보: GB 저항의 입경/온도 의존을 우리 σ_grain 에 명시.
  - 차이/주의: 그들 R_ion 은 **측정+TLM 피팅** 값(예측 솔버 아님) → frame[4] 외부 검증. 우리 σ_ionic(계산)·삼중항·
    Stage-E·MPM 우위 유지. CAM=NCM811(=우리 production, Kang 의 NCA 보다 정확) 단 입경 PSD 미보고 → 절대 매칭 주의.
- 문헌(Bazzoun, **LPSCl 동일소재 + LIGGGHTS 동일코드**): RNM = 우리 Holm/Kirchhoff 그대로
  (R=1/(2σr_c), Σ(φi−φj)/R=0). 실험 σ_eff,ion **0.137/0.101/0.065 mS/cm @ f_CAM 70/75/80** (400 MPa, EIS).
- 우리: 같은 솔버 물리. 추세 일치 — 작은 SE→σ↑, CAM↑→σ↓, 압력↑→σ↑(~400 포화 ≈ 우리 P_y 138).
- 차이: 그들 RNM은 **구속저항만**(field spreading 없음) → 고-CAM서 과소(80 % RNM 0.031 ≪ exp 0.065);
  우리 Stage-E 소성 접촉면적이 이 과소를 일부 보정. 그들은 σ_e/σ_thermal 없음(우리 삼중항 우위).
- 인사이트: **Bazzoun 실험 σ_eff,ion = 우리 σ_ionic의 외부 절대 검증점** (그들 vol% CAM:SE → 우리 φ_SE 매핑 후).
  "missing direct validation"(다중압력 LPSCl σ_ionic) 확보.
- 2026-12-21 추가 — 같은 1 저자 · 같은 재료 · 같은 측정 (대칭 완전 차단 셀 · Z 형 TLM · 400 MPa · ≈50 MPa) 의 **85 wt% 칸** = `bazzoun2026_resonant_acoustic_mixing_se_coating_ionic_percolation_high_loading_cathode` [Bazz26RAM]: σ_ion,eff **BM 0.047 · RAM 0.086 (본문) / 0.084 (SI 표 S2 셋 평균 · 표본 SD 0.019)** mS cm⁻¹ · σ_elec,eff BM 2.69 (본문) / 2.99 (표 S3 평균) · RAM 1.89 · 같은 조성 400 MPa 뺀 뒤 기공 BM 0.29 · RAM 0.18 — 조성 사다리 70/75/80 → 85 wt% 로 이어지는 실험 앵커 (혼합법이 다르니 '같은 공정' 가정 금지) · ⛔ 본문 '+83 %' 를 그대로 옮기지 않는다 (SI 로는 +77 %) · 결과 전 대조 항목으로만.
- **★ Doux 2020 (LPSCl, 실험) — 접촉-vs-압력 포화 + 비가역 (σ-vs-P 와 같은 계열)**:
  - Li 대칭셀 **임피던스 500→110→50→40→35→32 Ω** (1→5→10→15→20→25 MPa) → **~20–25 MPa 에서 포화**(plateau).
    ★ **압력↑→접촉↑→포화** = 우리 Heckel knee(P_y 138) / Bazzoun σ-포화@400 MPa 와 **같은 계열**의 "압력으로
    접촉 좋아지다 수확체감" 곡선. **단 Doux 는 Li/SE *계면* 접촉저항(Ω)**, 우리·Bazzoun 은 SE/SE *벌크망 σ* →
    **추세만** 비교(절대 직접대조 금지). 다중압력 σ 의 직접 데이터는 Bazzoun(RNM)·Cronau(protocol) 소유.
  - **비가역 이력:** 25→5 MPa release 시 임피던스 **초기 5 MPa 의 절반 이하(110→50 Ω)** 로 유지 → **압밀=비가역
    소성**(우리 MPM 영구변형·overlap 잔류·Heckel 비가역)의 거시 증거. ⇒ "**고압-제작 + 저압-운용**" 실용전략 근거.
  - **bulk LPSCl σ_pellet 2–2.5 mS/cm** (cold-press, GB+공극 포함) = Cronau µC-Br ~2.4 / Lee pristine 2.19 /
    Bazzoun pellet 1.02 / 우리 채택 3.0(단결정-라벨) 사이의 **또 하나의 LPSCl bulk 앵커** (스프레드로만, 절대대조 금지).
- **★ Lee 2025 (LPSCl + NCM811/82 + VGCF + PTFE, 실험)**:
  - **PTFE wt% σ 페널티 곡선** (Supp Fig 5, CAM:SSE:VGCF 80:17:3 고정, 75 MPa):
    PTFE 0.5 / 2 / 5 wt% → **σ_ionic 0.069 / 0.024 / 0.007 mS/cm** AND **σ_e 34 / 4.5 / 0.011 mS/cm** (≈3,000×↓).
    → ★ **우리가 못 갖던 데이터**: 우리 σ_e/σ_ionic 폼은 도전제 *추가*만 반영하고 **바인더가 접촉 막고 절연**하는
    페널티가 없음.  **Stage-2 흡수 1순위** — CBD가 σ_e에 *기여*(VGCF망)하면서 PTFE wt%↑면 **양쪽 다 급감**하는 비단조성.
  - **조성별 절대 σ 실측** (0.5 wt% production 양극): σ_ionic **0.076** (co) / 0.069 (free), σ_e **33–34** (VGCF망) mS/cm
    → 우리 σ_ionic(LOOCV 0.975)·σ_e(0.953) 폼의 추가 외부 절대점 (단 그들 VGCF 3·PTFE 0.5 wt% ≠ 우리 1·1 → 함량 보정 후 매핑).
  - **bulk LPSCl σ_ionic = 2.19 mS/cm** (pristine pellet) / 1.64 (ball-mill <1 µm) → Bazzoun pellet **1.02**·Cronau 단결정
    **3.0** 사이 = **세 번째 LPSCl bulk 앵커** (측정·입자·GB 차이 스프레드로만 사용, 절대 직접대조 금지).
  - 차이/주의: 실험이라 **솔버 없음**(우리 Kirchhoff/Holm·삼중항 σ_i/σ_e/σ_thermal 우위 유지); σ_ionic(SSE) 1.04(co)<1.29(free)는
    압밀 차 아니라 **측정 형상차**(free 500 µm vs co 50 µm) — intrinsic σ 비교 주의.
- **★ Kang(Jihyeon) 2025 (bollard binder, LIB 건식) — 바인더 σ 페널티의 *바인더별* 세분 근거** (상세 §C):
  바인더 필름 σ_ion **PTFE 4.88e-6 → PC_PTFE 1.31e-4 S/cm (27×)** — 앵커형 극성 바인더는 "완전 차단"이 아니라
  "약한 이온 전도상".  우리 W2 whatif 는 PTFE **σ_ion×0.74 고정** 페널티(바인더 종류 무관) → **바인더별 σ_ion
  입력으로 세분**할 문헌 근거(SDCP·PC류 극성/도전 바인더는 PTFE보다 덜 막음).  ⚠ 액체전해질 팽윤 필름 값 —
  ASSB SE-neck 차단과 물리 다름, **비율·방향만**.  양극 σ_e 1.30 S/cm(최고)는 분산효과(§C) — σ_e 폼의 바인더
  항이 아니라 A5 dispersion 축 증거.
  🔴 **2026-08-29 정정 — σ_ion 1위는 PC가 아니다**: Fig 3a 실물 판독 결과 **PVdF_PTFE 255 > CMC_PTFE 178 >
  PC_PTFE 131 > PAA_PTFE 127 ≫ PTFE 4.88** (×10⁻⁶ S/cm).  즉 "27×" 는 **PTFE-only 대비**일 뿐이고 PC는 5종 중
  **3위**다.  세분 페널티를 만들 때 "앵커형 바인더가 가장 덜 막는다" 로 쓰면 틀린다 — 맞는 서술은 **"PTFE만
  유독 2자릿수 낮고, 나머지 극성 바인더 4종은 127–255로 같은 대역"**.  측정도 SS│film│**liquid electrolyte**│SS
  구성이라 **팽윤량이 큰 바인더가 유리해지는** 측정임을 함께 밝힐 것.
- **★★★ [Lee25-EES] Kwon-Hyung Lee 2025 (EES 18, 8446; dual-fibrous PTFE, ⚠**액체계 LIB**, NCM811+CB, SE 0회) —
  "PTFE wt% → σ_e 페널티" 의 **두 번째 독립 곡선**이 첫 번째와 3자릿수 어긋난다 → 진짜 변수는 **탄소망 잉여도****
  (digest `papers/lee2025_dual_fibrous_ptfe_dry_electrode.md` §4.2 · §10.3)
  - **관측 (Fig S3b, digitized TREND; 스케일은 stated 1.29 재현으로 검증)** — PTFE+CB = 10 wt% 고정,
    `90 : x : 10−x`:
    | PTFE wt% | 0.5 | 1 | **3 (생산)** | 5 | 9.5 |
    |---|---|---|---|---|---|
    | ρ (Ω cm) | ≈1.05 | ≈1.14 | **1.29 (stated)** | ≈2.93 | ≈3.96 |
    ⇒ **0.5 → 1.0 wt% = −8.6 %** · **0.5 → 9.5 wt% = 저항 3.8배** 뿐.  무릎은 **3 → 5 wt%**.
  - **★★ 같은 축의 세 값을 나란히 놓으면 (섞지 말고 라벨할 것)**:
    | 출처 | 계 | 탄소 | PTFE 변화 | σ_e 변화 |
    |---|---|---|---|---|
    | **[Lee25-EES] (본 항목)** | 액체 LIB | **CB 9–9.5 wt%** | 0.5 → 9.5 wt% | **3.8배 저항↑** |
    | `lee2025_corolling` | **황화물 ASSB** | **VGCF 3 wt%** | 0.5 → 5 wt% | **σ_e 34 → 0.011 mS/cm ≈ 3,000배** |
    | **우리 STEP3 (CL-49, arm 0)** | 황화물 모델 | VGCF 3 wt% | PTFE **표현 ON/OFF** | SBE(1 wt%) **−25.2 %** · DBE(0.5) **−13.0 %** |
    ⇒ **PTFE 함량만으로는 이 스팬을 설명할 수 없다.**  ★ 성립하는 서술: **"PTFE 차단의 강도는
    탄소망의 *잉여도*(redundancy)가 정한다"** — 조밀한 CB 입자망(7–9.5 wt%)에서는 **부피 점유 수준**의
    완만한 페널티만 남고, 희박한 VGCF 섬유망(3 wt%)에서는 **표면 코팅 한 겹이 망을 끊는다**.
  - ★ **CL-49 해석이 강화된다**: 우리 복셀 모델은 **부피 점유만** 표현하고(코팅 없음) wt% 당 약 **−25 %** →
    0.5 → 1.0 wt% 구간에 **약 −12 %** 를 함의한다.  [Lee25-EES] 실측 **−8.6 %** 와 **1.4배 이내**다.
    ⇒ **"3,000배는 우리 복셀이 못 보는 표면-코팅 효과" 라는 CL-49 의 읽기가 외부 실측으로 뒷받침된다.**
  - ⚠⚠ **"검증" 이 아니라 "자릿수 정합"** 까지만: ⓐ **소재계가 다르다**(액체 LIB, SE 0 — 공극이 이온을 나르는
    계 = 이온상 반전) ⓑ **탄소가 다르다**(CB 입자망 ↔ VGCF 섬유망) ⓒ 그들 스윕은 **PTFE 를 올리면 CB 가 내려가는
    교란 스윕**이라 순수 PTFE 곡선이 아니다 ⓓ 우리 −25.2 % 는 **arm 0 한 팔(SE 없음)** ⓔ 그들 값은 **digitized**.
    ⓕ 측정 규약도 다르다(면내/체적 4탐침 DC 자립막 ↔ 우리 관통면 복셀 FV).
  - ⚠ **논문 내부 모순 1건**: 같은 Fig S3 의 (b) 는 CB **0.5 wt%** 를 3.96 Ω cm 로 재는데 (c) 는 CB **1 wt%**
    (탄소 2배)를 **"N/A"** 로 적는다.  N/A 가 "측정 불가" 인지 "막이 안 만들어짐" 인지 논문이 밝히지 않는다.
  - ★ **CB 퍼콜레이션 문턱 부수 획득** (Fig S3c, PTFE 3 wt% 고정): CB 1 → **N/A** · 3 → **≈19.7** ·
    **7 → 1.29** · 10 → ≈1.2 · 14 → ≈1.0 Ω cm ⇒ **3 → 7 wt% 사이에서 15배 붕괴**, 7 wt% 위는 수익 체감.
    (⚠ digitized TREND · 액체 LIB · CB 입자망 — 우리 VGCF 섬유망 문턱으로 옮기지 말 것.)
  - ★ **절대 σ_e 좌표 (전이 금지, 방향만)**: DDE **1.29 Ω cm = 775 mS/cm**, SDE 1.78 = 562.
    우리 모델 SBE 73 mS/cm(CL-46 Tier1)와는 **계가 달라 비교 대상이 아니다** — SE 가 부피의 40 %+ 를
    차지하지 않고 CB 가 10.7 vol% 인 계다.

- **★ Han 2025 (ICEP 이온전도 탄성 binder, Adv. Mater. 2506266, ⚠액체 LIB *습식* — Kang(J) bollard의 습식 자매편) —
  "binder=σ0 차단자"를 깨는 클래스의 *두 번째 독립점* + 7 nm coat ASR 스케일**
  (digest `papers/han2025_icep_conductive_elastic_binder.md`, CSV `docs/data/han2025_icep_binder_anchors.csv`):
  - **binder 필름 σ_ion 0.135 mS/cm**(ICEP-8, RT EIS SS|film|SS; PVDF 0.065 — 건식 PVDF로 불가능한 값 →
    둘 다 전해질-swollen 추정, SI 확인 필요) = σ_LPSCl bulk 1.6(Minnmann/Kim2025)의 **~1/12**.
    ★ **Kang(J) PC_PTFE 0.131 mS/cm와 사실상 동값 → "전도-binder 클래스 ~0.1 mS/cm" 가 독립 2편에서 수렴** —
    W2 binder-voxel σ_b 파라미터의 대표값으로 채택 가능(0 = PTFE ↔ 1.3e-4 S/cm급 = ICEP/PC/SDCP류).
    🔴 **2026-09-03 정정 — "~0.1 mS/cm 수렴" 은 세 번째 점에서 깨진다** (Jung 2026, 아래 항목):
    같은 SS\|필름\|SS(+전해질) 측정에서 **PAM 0.30 · PAMPS 0.605 mS/cm** 로 **4.6배** 위다.
    ⇒ 맞는 서술은 "수렴" 이 아니라 **"PTFE 만 2–3자릿수 낮고(0.005), 그 위는 관능기 따라
    0.13 → 0.26 → 0.30 → 0.61 로 계속 올라가는 밴드"**.  W2 σ_b 는 **단일 대표값이 아니라
    밴드 [0.13, 0.61] mS/cm 스윕**으로 두는 것이 정직하다.
  - **★ 7 nm coat의 film-ASR 스케일 논증(우리 유도, 논문 stated 아님)**: R = t/σ_b → ICEP ~7 nm 균일 coat ≈
    **5×10⁻³ Ω·cm²**(무시) vs 같은 7 nm 절연-binder(σ≲1e-10 S/cm) ≥ **10³–10⁴ Ω·cm²**(지배) — Bielefeld2020
    AM/SE 면접촉 40·Kim2025 R_ct 22–453 Ω·cm² 예산 대비 **"AM-coat 허용여부는 binder 화학이 정한다"**.
    → A4/W2에서 coat형 binder는 σ_b에 따라 계면 conductance 수정항으로(차단↔투명 스위치).
  - **셀-레벨 발현 사슬(실측)**: binder-σ 2.1× → GITT **D_Li 0.42 vs 0.18 ×10⁻⁷ cm²/s·R_internal 31.0 vs
    57.2 Ω** → z-Raman redox 균일(PVDF 바닥 E_g/A₁g 0.84 = 미반응) → **로딩 상한 62.4 vs ~40.7 mg/cm²** —
    "binder 수송성이 두께 상한을 정한다"의 정량 사슬(우리 Phase-5 graded-z 출력이 예측해야 할 관측량).
  - ⚠ 액체-swollen 전도 메커니즘 개연 → **건식 ASSB(SDCP dry)로 σ 절대값 이식 금지**(SDCP 자체 측정 필요);
    복합 σ_eff·porosity·조성·캘린더링 전무(습식 LIB, Experimental=SI-only) → 압밀·수송 절대축 비교 불가,
    **binder 물성 앵커 전용**.

- **★★ Jung 2026 (PAMPS-그래프팅 CNT, Adv. Mater. 38 e16395, ⚠액체 카보네이트 Li-metal 셀 — 황화물 0회) —
  ① 우리 원고 `[36]` 의 provenance 판정 ② binder-필름 σ_ion 클래스 **세 번째 점** ③ **σ_e 규약 경고**
  (digest `papers/jung2026_pamps_cnt_crosstalk_high_loading_lmb.md`):
  - ★★★ **provenance: D13 펠릿 보정의 3.57 / 0.97 / 2.86 mS/cm 는 이 논문 값이 아니다.**
    본문 13 pp + SI(Methods·그림 40·표 4) 전수 판독 결과 **LPSCl 0회 · 펠릿 0회 · 9:1 바인더:SE 0회 ·
    DC 분극 σ_e 0회**.  우리 원고 문장이 가리키는 `(Figures 2h·2i, S8·S9)` 는 **원고 자신의 그림**
    = **저자 자체 측정**이고, `[36]` 은 같은 문단 `[34]`(PEDOT Raman 귀속)·`[35]`(self-doping 원전)와
    **같은 자리의 선례 인용**이다.  ⇒ **펠릿의 성형압·측정압·온도는 이 논문에서 확정 불가**이고
    **우리 원고 Experimental Section 에도 미기재**(433/200 MPa 는 mold cell 조립압으로 별개) —
    `조건 미기록` 라벨을 달고 협력자에게 5개(성형압·인가압·온도·두께/면적·블로킹 전극재질)를 물어야 닫힌다.
  - **binder 필름 σ_ion: PAMPS 6.05×10⁻⁴ S/cm (stated) · PAM ≈3.0×10⁻⁴ (Fig S4b digitized)** —
    SS\|자립필름\|SS **+ 전해질 주입**, EIS **1 MHz–100 mHz**.  ⚠ **두께·면적·온도·압력 전부 미기재**
    (σ=L/RA 인데 L·A 가 없다 → 저자 산출값을 그대로 받는 것, 검산 불가).
    ⇒ 위 Han/Kang(J) "~0.1 수렴" 을 깨는 세 번째 점 (정정 반영 완료).
  - ★★ **σ_e 규약 경고 (CL-38 축)**: 같은 "전극 전자전도도" 가 규약에 따라 **5 자릿수** 벌어진다 —
    **면내 4-point probe ≈8.5 S/cm**(Fig S5 digitized; ⚠ 시편 정체가 SI Methods "each electrode" ↔
    캡션 "CNTs" 로 **모호**) vs **우리 복셀 FV 5.40×10⁻² S/cm**(centerline 8팔) vs
    **관통면 대칭셀 TLM 1.2145×10⁻⁴ S/cm**(우리 원고 Fig 4c, CL-38 2026-09-02 확정판).
    ⇒ **"우리 σ_e 가 과대" 는 규약을 붙여야 뜻이 있다 — SBE 444배 · DBE 472배(PTFE 미표현 595배),
    모두 "관통면 대칭셀 TLM 대비".**  ★ 반면 **비(比)는 실험 1.2310 이 우리 1.1237(PTFE 미표현) ↔
    1.3078(centerline) 사이에 든다** (⛔ "맞췄다" 아님 — 규약 미선택이므로 **괄호**).
    ⚠⚠ **CL-38 의 반증이 아니다** — Jung 전극은 LPSCl 0 % · 탄소가 CNT · **측정방향이 면내**로
    세 축이 동시에 다르다.  이 논문이 주는 것은 **"σ_e 절대값은 규약이 자릿수를 정한다"** 는 경고뿐.
    ★ 부수: 펠릿 σ_e(≈3×10⁻⁸ S/cm)에서는 2-전극 DC 가 **벌크만 잰다**(R_bulk ≈ MΩ ≫ 접촉 kΩ,
    ⚠ 두께 0.5 mm·13 mm 다이 **가정 위의 우리 산술**) ⇒ D13 의 "펠릿 DC = 벌크" 전제는 안전.
  - **고로딩 병목의 순서**(우리 두께 축과 대비): ① **1차 병목은 수송이 아니라 가공성** —
    B-CNT 는 **30 mg cm⁻²(6.0 mAh cm⁻²) 초과에서 크랙으로 셀이 죽는다**(Fig S35); PAMPS-CNT 는
    **58.4 mg cm⁻²(11.7 mAh cm⁻²)** 까지 균일 캐스팅.  ② 그 다음이 **이온·고체확산·입자간 저항**
    (in-situ 3전극 DRT: B-CNT 의 RDS 는 저주파 τ≈1 s 밴드, PAMPS 는 전하이동 창으로 이동).
    ③ **전자는 병목이 아니다** — 4pp σ_e 가 **8.5 ≈ 8.45 로 동일**한데 성능은 크게 갈린다
    = **"전자 고정 · 이온만 변화" 대조군**(우리 SBE↔DBE 는 둘을 동시에 바꿔 이 분리가 없다).
  - ⚠ **"Dual interfacial stability" 는 CEI(NCM\|전해질) + SEI(Li\|전해질)** 이고 **집전체 계면이 아니다**
    ⇒ 우리 C-SUS/집전체 축은 **여기서 정량화되지 않는다**(§F 유지).  인접 관측은 Fig S12b
    (고분자-코팅 Al 의 산화 안정성이 PAMPS 쪽 "약간" 우수 — **정량 없음**) 하나뿐.
  - ⚠ 이식 금지: 액체 전해질이 기공을 채우는 계라 **로딩 상한·σ 절대값·계면 화학 수치 전부 이식 불가**.
    살아남는 것은 **측정 규약**(4pp vs 2전극 DC · DRT τ-창 라벨링 · PEEK-와셔 전극-only EIS ·
    3D 레이저 z-요철 ±21/±16/±14 µm 로 분산 정량 · EA+CIC 첨가제 소모 물질수지)뿐.
  - ⚠ PITT D_Li 절대값 **인용 금지** (Eq 2 의 L = 전극 두께가 논문 어디에도 없고 Fig 5b 에 **단위 미표기**);
    Fig 5c/d 애노드 과전압 주석(−0.186 → −0.132 **"mV"**)이 본문("reduced by 50 mV")과 **단위가 어긋난다**.

- **★ Bielefeld 2019 (GeoDict 구조-모델링, Janek 그룹, 우리와 가장 가까운 *구조-모델링 peer*) — percolation 추세는
  교차검증, 단 σ는 *안 풂***  (digest `docs/lit_bielefeld2019_microstructural_modeling_composite_cathodes.md`):
  - **σ 절대값 *미산출*:** 이 논문은 유효 전도도를 *안 푼다* — **percolation 존재 + cluster 부피(utilization) + 기하
    active interface**까지만.  constriction/contact 저항은 **명시적으로 "future work"**(ref 36 = **Greenwood 1966**,
    우리 Holm 1967과 같은 계보).  ⇒ 우리 σ_ionic 0.04–0.18·Bazzoun 0.137 과 **σ 직접 수치 비교 불가** — 비교 가능한 건
    *percolation 임계·utilization·active interface 추세*뿐.  ★ **바로 이 칸(constriction σ)을 우리(+같은 그룹 후속
    Bazzoun RNM)이 채움** = 우리 transport novelty의 정확한 위치.
  - **추세 일치(frame[4] 구조 descriptor):** (i) **고-AM → 이온 한계(AM>79 vol%), 저-AM → 전자 한계(AM<69 vol%),
    중간 좁은 창(69–79 vol%)**(Fig7) = 우리 dead-SE/dead-AM 양끝 + Minnmann 2021 "CAM↑→σ_ion↓·σ_e↑·42 vol% 교차"와
    같은 trade-off; (ii) **작은 입자 → 저-분율 percolation**(Fig5–6) = 우리 size=packing; (iii) **utilization θ_ν=V_c/V_ν**
    = 우리 f_AM^cc/dead-AM; (iv) **β=0.41**(3D site-perc, Fig4) = 우리 √(φ−φc)·φ^4 percolation-backbone 지수 이론 정당화.
  - **흡수할 정량식:** 전자 percolation 임계 **p_c=7.83·ln(d_AM/µm)+36.67 vol%**(Fig6) → 우리 σ_e 입경 의존·dead-AM
    임계와 대조.  **이상 조성 62/38(5%)·66/34(10%)·72/28 vol%(20%)**(=NCM622+LPS 80/82/86 wt%) → 우리 production core
    (AM 70–85 wt%) 상단과 정합 + porosity↑→AM↑ 이동.  데이터 `docs/data/bielefeld2019_percolation.csv`.
  - ⚠ **placement(입력 porosity) ≠ 우리 압밀(측정 porosity)** → σ·porosity 절대 동일시 금지, *구조 추세만*.  재료-무관
    (NCM+LPS는 wt% 환산용 예시) → 소재-특이 절대값 끌어오기 금지.

- **★ Bielefeld 2020 (GeoDict flux-PDE σ_eff + 바인더, Janek 그룹) — 2019의 *σ-추가 후속편*; σ는 *연속체*로 풂(constriction
  없음=상한), 바인더-블로킹은 우리 CBD 직접 cross-check** (digest `docs/lit_bielefeld2020_effective_ionic_conductivity_binder.md`,
  CSV `docs/data/bielefeld2020_sigma_binder.csv`; ⚠위시리스트 "2022"=오기, 실제 **2020**):
  - **★ σ-method = 연속체 flux-PDE(EJ-HEAT, ∇·(−σ∇φ)=0, voxel harmonic avg) → point-contact constriction *없음***:
    2019가 "σ=future work(Greenwood)"로 미룬 σ_eff,ion+τ²를 *이 논문이 풀었다* — 단 **SE 상을 연속 매질로** 다뤄
    **SE-SE 점접촉 수렴저항(Holm/Greenwood)을 입자별로 안 푼다**(넣는 건 AM/SE *면*접촉저항 40 Ω·cm²뿐). ⇒ σ_eff,ion =
    **강체-접촉 granular망의 상한(upper bound)** → ★ **우리 Kirchhoff/Holm σ_ionic·Bazzoun RNM σ는 그 아래로 좁힘만큼
    깎인다**(절대 동일시 금지, 우리가 *더하는* 핵심 = constriction). σ-검증은 **Kato재구성 0.68 vs 실측 0.73 mS/cm 1점**
    (LCO+LGPS, NCM811+LPSCl 아님 → 소재 절대전이 금지, 추세/방법만).
  - **추세 일치(frame[4] 구조 descriptor):** (i) **CAM↑→σ_eff,ion↓**(Fig1, 선형) = 우리 σ_ionic + Minnmann2021 + Bazzoun;
    (ii) **porosity↑→σ_eff↓(5% void가 20% void 대비 σ *2×*, Fig4)** = 우리 √φ_eff·porosity-중심 모델링; (iii) **고-AM서
    σ_eff abrupt drop(65:35 초과)** = 우리 dead-SE; (iv) **τ²-vs-조성 2→10** = 우리 τ_Laplace/R_brug.
  - **★ Bruggeman 4× 과소(Fig2, Eq18/19):** 표준 Bruggeman τ²=ε^(−1/2)가 모델 τ²를 *4배* 과소평가, 수정 γ·ε^(−α)는
    α∈[2.02,1.21]·γ∈[0.32,0.67]로 비물리 → ★ **우리 R_brug_over_full_physics(σ_thermal Ridge) 사용·Bruggeman 불신의
    권위 있는 외부 근거**.
  - **입경 효과 = 부호 같되 *채널 반대*(주의):** 그들 **작은 AM→이온 σ_eff↓·τ²↑**(작은 AM=우회 장애물 多) vs 우리·Bazzoun
    **작은 SE→σ↑**(작은 SE=전도체 접촉 多) — **모순 아님**: SE 잘게·AM 굵게 = 이온 최적(같은 그림); + 2019 "작은 AM→전자↑"
    합치면 **작은 AM = 전자↑·이온↓ trade-off**.
  - **★ 바인더(CBD) 영향 = 우리 CBD/voxel σ-블로킹 직접 cross-check** (Fig5, V(B):V(AM)=0.05/0.10, *interfacial meniscus*
    배치): **σ_eff급감 + τ² 4.2→6.4→10(70:30) + active interface −17~43%(저-AM)·−29~82%(고-AM)**. "binder impedes/blocks
    ionic pathways; not all SE particles contribute." = ★ **우리 voxel σ_ionic 블로킹(SuperP 0.0168<VGCF 0.0298 mS/cm,
    SuperP ~1.8× 더 막음)·#271 Hong PTFE(0.087→0.064, −26%)·Lee2025 PTFE(0.069→0.007, −90%)와 同 σ-블로킹 물리.**
    - ⚠ **배치 차이:** 그들 = **AM 표면 interfacial meniscus** → *AM/SE active interface*를 우선 막음(고-AM −82%); 우리
      voxel = *SE 이온망 bulk* 차단. → **interfacial(그들) vs bulk(우리) 배치 비교가 cross-check 거리.**
    - ⚠ **둘 다 *양의 역학효과 없음*:** Bielefeld·우리 voxel 둘 다 바인더를 σ=0 obstacle(전도 차단)로만 봄 → **#271 Hong이
      지적한 PTFE void-억제(28.7→22.3 vol% densification 도움)가 *둘 다* 빠짐** → MPM/DEM 역학에서 보강.
    - ★ **흡수 타깃:** (i) **active interface 손실의 고-AM 비선형성(−43~82%)** → 우리 coverage/A_AM-SE 폼에 바인더 항
      추가 시 고-AM서 더 급감하게; (ii) interfacial vs bulk 배치 RVE 비교; (iii) void-fill 역학효과(Hong).
  - ⚠ **placement(입력 porosity, 2019 계승) ≠ 우리 압밀(측정 porosity)** → σ·porosity 절대 동일시 금지, 추세만; σ-검증계
    **LCO+LGPS**(NCM811+LPSCl 아님) → σ 절대전이 금지; 바인더 morphology = *형상 없는 meniscus*(실제 PTFE fibril/SuperP
    응집 morphology 효과 없음).

- **★⭐(우리-랩) Kang & Shin 2025 (실험 EIS-TLM) — 사이클 *열화 시그니처* (정적 우리 σ엔 없는 시간축)**:
  - **Z-type TLM 분해**(회로 Fig S6: r_Ohmic—(r_anode‖cpe)—양극[r_ion + (cpe_int‖(r_int+Z_w))]) → **R_ion(이온망)
    거의 불변**(B-NCA 5.7→6.7) **vs R_int(계면) 113.5→501.8(4.4×)·R_w(Warburg) 70.7→353.4(5×) 급등**(75→100 cyc).
    ★ **"R_ion stable / R_int+R_w rising" = 균열의 명확한 시그니처** — **R_w ∝ δ_s**(eq 2, 확산거리) → 큰 입자 =
    긴 δ_s = 큰 R_w; 균열이 tortuosity↑로 R_w 추가 증가.  U-NCA는 R_int 1.5×·R_w 2.1×로 완만(안정).
  - 차이/주의: 그들 R_ion/R_int/R_w는 **실험 측정값 + TLM 피팅**이지 *예측 솔버* 산출이 아니다(FEM은 σ_ion=0.02
    S/m·σ_e=1 S/m을 *입력*만, σ_eff를 *안 풂*) → 우리 Kirchhoff/Holm σ-솔버와 **방법이 다름**.  우리는 *정적* σ만
    예측 → 이 "사이클 R_int/R_w↑" 열화 패턴은 **우리 미보유 시간축**(흡수 후보 = backlog B6에 *사이클-Warburg*).
  - **LZO 코팅이 R_w를 고정**(50→100 cyc **+1.2 Ω·cm²만** vs bare +176.7) = 균열 억제 직접증거 → "코팅→계면
    안정→δ_s 유지→R_w 평탄"의 transport 입증.

- **📌 Li(Yang) 2026 ECER 리뷰원고(심사중) — 조성 균형·carbon·구배·면용량의 리뷰 좌표 (B축 서사 보강)**:
  - **조성 = 이온-전자 동적 균형**: CAM 과다 → SE 망 파편화 → 분극·용량저하 / SE 과다 → CAM 분산 → 전자망 단절
    [143 Fig 9a: CAM 40–90 wt% × 입경 3.0/6.2/10.3 µm 채널단절 지도] = 우리 AM%-σ 트레이드오프·dead-AM 경고·σ_e f_p
    항의 리뷰판 — 우리 결과를 문헌 프레임에 얹을 때 이 그림 인용.
  - ★ **carbon 부피점유 [147] = 우리 랩 Kim2024(AFM 34,2409318) 그대로 인용됨**(Fig 9c) — "구형 CB가 SE 유효부피 점유·
    Li⁺ 채널 협착·국부 전자농집→황화물 분해 가속; fiber/flake 우위" = 우리 A4/A5·CBD voxel·SuperP-vs-VGCF 형상 구분의
    앵커 계보가 리뷰급 승인을 받은 것.
  - **구배 전극**: 집전체측 carbon↑/분리막측 SE↑[149] + **3-layer NCM83/LPSCl σ_e/σ_ion sim+exp 실증**[152 Schlautmann
    2025 ACS EL] = **A7 Phase-5 graded-z 직접 문헌 앵커** (Fig 10c).
  - **면용량 목표선**: 현 1–2 → **>3 mAh/cm²** 필요[144] → 우리 SDCP 3.18 mAh 캠페인 = 목표선 위 사례로 포지셔닝.
  - **코팅 4요건+두께 딜레마**[154]: σ_ion↑·σ_e↓·화학안정·기계유연 + "얇음=차단실패/두꺼움=이온저항" = 우리 STEP4
    ASR_film hook·SDCP σ_SDCP {15/50/150/1500} 스윕(+0.8→+63.4 %)이 정량으로 답하는 질문 구조.
  - **Kim YJ 2024 [150] (ESM 71,103607)**: 3D 미세구조 위 SOC·전해질 전류밀도·활성/비활성 NCM·von Mises σ 동시 시각화 =
    우리 STEP3/STEP4 voxel 그림과 가장 유사한 문헌 그림 → **WISHLIST digest 후보**.
  - ⚠ 리뷰 자체는 σ 수치 앵커 없음(σ_eff 실측은 Minnmann/Bazzoun/Kim2025 유지); 재료군 σ 범위(황화물 10⁻⁴–10⁻² S/cm)만.

- **★★ Nam 2026 ACS EL (primer layer / 집전체 계면, `nam2026_primer_layer_dry_electrode_collector`) — ① Holm ½ 의 독립 재현 ② `R_collector` 3-직렬 분해 ③ "층위 혼동" 경고**:
  - ★ **j_peak ∝ A_contact^(−0.54)** — AFM 실측 primer 지형 위에서 **ΔV=1 V Ohm 정상상태**(= 우리 STEP3 복셀 FV 와
    동형 방정식)를 풀어 얻은 **계면 전류집중 계수** 1.62 / 1.30 / 1.20 (C100 / S100 / S50C50) 을 **상대 접촉면적**
    1.00 / 1.54 / 1.72 (본문 stated) 에 대해 로그회귀 → **기울기 −0.541** (쌍별 −0.510 / −0.553).
    ⇒ 우리 σ_ionic `cov^½` · σ_e `√A_AM-AM` 의 뿌리인 **Holm 1967 협착 1/√A 를 서로 보정한 적 없는 경로가 재현**
    (frame[4]). ⚠ **n=3 · j 는 도판 판독 → "consistent with ½" 까지만, 지수 인용 금지.**
    **→ 3차 확인 도구 완성 (2026-08-11)**: `scripts/holm_exponent_from_field.py` (selftest 17/17).
    ★ 설계 요점 = **크기 교란 통제** — A = (cov/100)·4πr² 이라 log A = log cov + 2 log r 이고, j 가 다른 이유로 r 에
    의존하면 순진한 회귀가 크기효과를 협착 지수로 착각한다 → `partial_slope`(log j ~ log A + log r) 가 **정본**,
    naive 는 문헌 3-점 집계와 같은 형태라는 이유로만 병기. selftest 가 재현: r^0.8 을 섞으면 naive 는 |편향|>0.10
    인데 partial 은 −0.5 를 0.03 안에서 지킨다. ⚠ payload 의 `je` 는 입자 복셀 **평균** |J_z| 이지 peak 이 아니라
    (Nam 은 peak) 결과는 **하한**으로 읽을 것. **실데이터 실행 대기**(payload 는 WSL/V100 쪽).
  - ★ **`R_collector` 는 한 덩어리가 아니라 3-직렬**: `R_(CC|primer)` + `R_(primer,bulk)` + **`R_(primer|electrode)`(지배항)**.
    증거 = **C100(순수 CNT)이 앞 두 항 최소**(CNT σ 최고 · **porosity ~4 %** 최저 · primer↔CC 계면저항 최저)**인데
    전극-레벨 계면저항은 최대**. ⇒ 우리 `rint_eis_anchors.csv` 의 `carbon_coated`/`C-SUS_primer` 를 **"코팅 유무"
    1-노브로 두면 안 되고 (조성·두께·거칠기·순응성) 4-노브**로 봐야 한다. 기존 앵커 `collector_coated_pristine =
    3.5–10 Ω·cm²(~5× bare)` 의 **밴드 폭이 실은 조성 자유도**일 가능성.
  - **배수 비교 (order-of-magnitude 만)**: 그들 사이클후 Nyquist **w/o 330 Ω : best(S50C50/S25C75) 78 Ω ≈ 4.2×**
    vs 우리 랩 cycled **bare-Al SBE 110 : C-SUS 30 ≈ 3.7 Ω·cm²배**. 방향·크기 유사하나 ⚠ **그들은 Ω(면적 미기재,
    Ω·cm² 변환 불가)·액체 LIB·200 cyc**, 우리는 **Ω·cm²·황화물·1000 cyc** → **정량 앵커 아님, 정성 corroboration.**
    ⚠ 게다가 **같은 연세대 DTBL 그룹**이라 우리 Fig6e 유래 앵커와 완전 독립이 아닐 수 있다.
  - **"층위 혼동" 경고 = 우리가 두 번 겪은 함정의 문헌판**: (i) primer 단독으론 최고인 C100 이 전극을 얹으면 최악
    ↔ 우리 **SDCP 의 옛(vox 0.4) 관찰 — σ_e 이득인데 하중분담 10→7 % 역행(직렬 시그니처)** (⛔ 그 캠페인 수치는 격자 산물로 **철회** — 원장 `CL-24`, 인용 금지); (ii) 그들 Fig 4d 전류 컬러바 **0–5 A/cm² 는
    @ΔV=1 V 프로브 스케일**(실제 1C = 4.0 mA/cm² → 3 오더 차) ↔ 우리 **@1V 수송프로브 ≠ @1C 운전** 라벨링 규약.
    ⇒ **일반화: 국소 전도도 개선은 그것이 직렬 병목이 아닐 때만 전달된다.**
  - **인용 가능 수치(stated)**: SAICAS 접착 **345(w/o) → 586/568/550/477/448 N/m**(S100→C100, +70…+30 %) ·
    Sq **70±8 / 69±9 / 71±15 / 98±16 / 198±49 nm** · **탄성회복비 61.5→93.5 %**(digitized) · 5C **1.12 mAh/cm²
    (28.7 %) vs w/o 0.27(6.9 %)** · 200 cyc 유지율 **89 / 84.3 / 79.2 / 78.8 / 77.7 / 66.4 %** · 1C = 4.0 mA/cm² ·
    PTFE **18** / Al **40** / primer **~60 mN/m** · CB **37 nm** / MWCNT **⌀12 nm** · primer **~0.5 mg/cm²**.
  - ✅ **SI 확보 완료 (2026-08-11, PDF 38 p — DOCX 아니었다)** ⇒ **이제 R_collector 절대 앵커를 준다**:
    - ★ **전극↔집전체 계면 ASR (Fig S8b)**: **w/o primer 32.0 → 최적(S25C75/S50C50) 15.9/16.2 mΩ·cm² (2.0×↓)**.
      같은 그림 (a) 의 **벌크 저항률은 404–441 mΩ·cm 로 조성 무관**(오차 안) ⇒ **primer 가 바꾸는 것은 계면 항 하나뿐**
      임이 실측으로 분리돼 있다. `docs/data/rint_eis_anchors.csv` 에 6 행 등록(nam2026_Rcoll_*).
      ⚠ 측정 = **전극 저항 측정기(DC·무전해액)** → chemistry 무관한 **전자 접촉 ASR** 이라 액체계 논문이지만
      우리 R_collector 항에 **형태·크기 모두 쓸 수 있다**(σ 나 R_ct 처럼 전이 금지 대상이 아니다).
    - ★ **크기 판정**: 우리 코퍼스 중앙값(n=85, L=97.6 µm) ASR_ion **64.9** / ASR_e **1.400 Ω·cm²** 대비
      R_collector 0.0320 = **ASR_ion 의 0.049 % · ASR_e 의 2.29 %** (최적 primer 0.0159 → 1.14 %).
      ⇒ **이온 경로엔 무시 가능, 전자 경로엔 2 % 급 실재 항.** "집전체를 고쳐 성능을 올린다"는 서사는
      **이온 경로가 46× 큰 우리 황화물 스택으로 그대로 오지 않는다** — 유계 소항으로 둘 것.
    - ★ **DCIR 성장 배수가 조성 무관** (Fig S15a→S20a, @50 % SoC): w/o **42→93.5 (2.23×)** vs S50C50
      **17.5→40.5 (2.31×)** — 절대값은 2.4× 차인데 배수는 2.1–2.6× 같은 밴드. ⇒ **집전체 계면 개선은
      R_int(N) 의 *절편* 만 낮추고 *기울기(열화율)* 는 바꾸지 않는다** = 우리 다-항 분해에서
      **R_collector(N) 은 지배적 N-의존 항이 아니다**(성장은 R_chem·접촉손실 쪽). ⚠ 액체계 + 사이클 수 미명시
      → `FORM/METHOD-ONLY`, 배수 자체를 황화물로 전이 금지.
    - Fig S10 원도판 확인 **1.00 / 1.55 / 1.72** (본문 stated 1.54/1.72 와 일치) → −0.54 지수의 x 축 확정.
    - Table S2 그들 σ_e 모델 입력: NCM622 **0.453** · CBD **375** · primer **800 S/m** (전부 문헌 인용).
      ⚠ 우리 σ_AM(e) LOCKED 10/5 mS/cm = 1000/500 S/m 과 **3 오더 차** — 그들은 분말/단결정 고유값, 우리는
      코퍼스-fit 엔드포인트라 **다른 양**이다(누가 맞나 묻지 말 것). 그들 CBD 375 ↔ 우리 carbon 1000 S/m 은 같은 자리·2.7× = 같은 오더 ✓.
    - **여전히 못 쓰는 것**: R_ct/R_film/DCIR 의 **Ω → Ω·cm² 변환**(SI Experimental 에도 코인셀 **전극 지름 없음**,
      2032 형이라는 것만) · peel 의 **N → N/m**(시편 폭 미명시 → SAICAS 345–586 N/m 과도 비교 불가) · **사이클 수**.
    - 원본 추출표: `docs/data/nam2026_primer_si_values.csv` (stoic-knuth). 그림 33 장 크로핑 완료(`litdb/figures/`).
  - ⚠ **액체계 NCM622‖흑연** — ASSB 아님. 액체는 전해액이 공극을 채워 이온경로를 보전하지만 **ASSB 는 접촉면적이
    이온·전자 유일 경로** → 접촉면적 효과는 ASSB 에서 **더 커야** 한다(추정, 검증 안 됨). **절대 σ·R 전이 금지.**
  - ⚠ **본문 자체 오류**(카드 §4.3): "**E 가 Super P 와 함께 단조 증가**"는 Fig 3f 판독과 어긋남
    (S75C25 52 < S50C50 77) → "S100 만 3× 뻣뻣"으로 축소. **(유효)**
  - ✅ **OWRK 판정 정정 (2026-08-11, SI Table S3/S4 로 검정)** — 이전 "인용 금지"는 **부분 철회**:
    - 실측 분해(mN/m): **Al 34.1/1.0 · PTFE 15.4/1.0** · primer 45.4–48.0 / 10.1–19.5 · NCM622 37.8/23.6.
      이 값으로 `W = 2√(γ₁ᵈγ₂ᵈ)+2√(γ₁ᵖγ₂ᵖ)` 를 다시 계산하면 **Table S4 의 9 개 값을 전부 ±0.12 안에서 재현**
      (W(Al↔PTFE) 계산 47.83 vs stated 47.8) → **그들의 산술은 정확하다.**
    - **내 반증 예측(“primer γᵈ≈40 이면 이득 0”)은 틀렸다** — primer 분산 성분이 **45–48 로 Al 34.1 보다 훨씬 커서**
      W(PTFE↔primer) 59.2–63.2 vs W(PTFE↔bare Al) **47.8** = **+23.8~32.1 %**. ⇒ **"코팅하면 PTFE 친화도가 오른다"는
      인용 가능.**
    - **단 더 날카로운 반증이 남는다**: W 는 **조성 순위를 설명하지 못한다**. W 내림차순
      S100 63.2 > S25C75 62.1 > **C100 61.9** > S75C25 60.6 > S50C50 59.2 vs peel(Fig S3c) 내림차순
      S25C75 0.86 > S100 0.83 > S75C25 0.77 > S50C50 0.73 > **C100 0.59** — Spearman **+0.60 (n=5)**,
      **C100 은 W 3 위인데 peel 꼴찌**. ⇒ **표면에너지는 bare→primer 계단(+25 % 남짓)만 설명하고, primer 조성 간
      순위는 §3.4 거칠기·비가역 변형(기계적 물림)이 만든다 = 두 기전이 직렬로 다른 일을 한다.**
      (원래 카드의 직관보다 오히려 강한 진술이고, **SI 없이는 쓸 수 없던 문장**이다.)

- **★★ Luan 2025 AFM (`luan2025_graded_cathode_400whkg_pouch`) — 이온/전자 비대칭의 실험판 + σ_e 폼의 유효범위 하한.**
  - ★ **LPSC bulk σ_ion = 2 ± 0.1 mS/cm (stated)** → 펠릿급 앵커 **4번째**: Bazzoun **1.02** · Minnmann **1.6** ·
    Kim2025 **1.6** · **Luan 2.0**. ⇒ 펠릿 밴드 **1.0–2.0**, Cronau 단결정 **3.0** 아래 = GB 포함 서열 일관 ✓
    (우리 `σ_grain = 3.0 × Cronau(r_SE)` 의 이중계상 점검이 또 한 번 통과).
    ⛔ **정정 2026-09-25 ([Cronau] SI 정독 — 이 절 맨 위 블록 참조)**: 위 두 줄의 **전제("Cronau 3.0 = 단결정")가 틀렸다** —
    3.0 은 **µC-Li₆PS₅Cl 펠릿을 적층압 ≥150 MPa 에서 잰 평탄(≈2.9–3.5, digitized) 의 하단**이다.  양쪽 다 펠릿이므로
    *"GB 포함 서열 일관 ✓"* 과 *"이중계상 점검 통과"* 는 **근거를 잃는다** (철회가 아니라 **보류** — 서열 자체는 맞을 수 있으나
    이유가 입계 유무가 아니다).  1.0–2.0 ↔ 2.9–3.5 의 간격 후보: **측정 적층압**(같은 µC-LPSCl 이 ~50 MPa 에서 1.70–2.43) ·
    **결정도 클래스**(같은 실험실 GC-LPSCl 0.70–1.05) · 합성/입도.  ⬜ 각 앵커 카드의 **측정 적층압 확인**이 필요하다 (미실행).
    ⛔ **복합 σ_ion 은 측정 안 함** → 이온 절대앵커는 여전히 Bazzoun/Minnmann 뿐.
  - ★★ **σ_e vs SE 함량 (Fig 7b, DC 분극 9점, carbon 0.5 wt% 고정): SE 10→90 wt% 에서 ~6 자릿수 붕괴**,
    그리고 **용량이 같은 자리(50→60 wt%)에서 함께 붕괴** (Fig 7a: 용량 **≈127 → ≈7 mAh g⁻¹**).
    **DERIVED(ours)** ρ(4.8/1.86/2.0) 환산 시 붕괴 위치 = **φ_AM(of solid) ≈ 0.28 → 0.20** = 3D 구충전
    퍼콜레이션 문턱대. ⇒ **우리 σ_e Stage 22.5 폼에는 φ_AM 문턱항이 없다**(φ_AM⁴ 뿐).
    우리 corpus 는 AM 60–95 wt% = **φ_AM(solid) 0.37–0.88 로 전부 문턱 위**라 폼은 안전하지만,
    **"φ_AM(of solid) < 0.3 외삽 금지"** 를 `our_dem_baseline.md §4` 와 σ_e 문서에 못박을 것.
  - ★★ **용량은 SE 함량에 대해 단봉(dome), 최적 SE ≈ 20 wt%** — "SE 많을수록 이온경로가 좋다"의 실험 반증.
    SE 를 더 넣으면 절연체 부피가 늘어 **전자망이 죽는다** = 우리 σ_e/σ_ion trade-off 서사(Kim2024 carbon
    부피점유 · Cho2024 VGCF 양면성)의 **SE 쪽 대칭 사례**.
  - ★★★ **frame[4] 교차검증 — "전자망은 싸고 병목은 이온"을 우리가 숫자로 갖고 있다.**
    Luan: **이온 구배 = +10.0 %(vs uniform)/+15.0 %(vs reverse) 실험**, **전자(도전재) 구배 = ≈+2 % 시뮬뿐**,
    본문 stated *"even limited amounts of conductive agent can fulfill the electronic transport requirements."*
    우리 STEP4 운전-φ(z): **2C 옴강하 = 전자 0.01–0.03 mV vs 이온 84–90 mV (≈3000–9000×)**.
    ⇒ 완전히 다른 두 경로(실측+COMSOL 연속체 ↔ 우리 Kirchhoff 접촉망+STEP4)가 **같은 비대칭**을 낸다.
    **우리가 그들 정성 주장의 정량 근거**다 (§E 로도 중복 기재).
    ⚠ **조건부**: 이 비대칭은 **CAM-rich 영역 한정**. Luan Fig 7a/b 가 SE ≥ 50 wt% 에서 **전자가 율속으로 역전**
    됨을 보였고 우리 corpus 는 그 영역에 없다 → 두 결과는 서로의 유효범위를 보완하는 관계.
  - ⚠⚠ **σ_e 절대값 인용 금지 — 100× 단위 결함.** 본문 Experimental 은 COMSOL 입력을
    **"0.5 % carbon → 1.7 S m⁻¹, 0 % → 0.0017 S m⁻¹"**(= 17 / 0.017 mS cm⁻¹)이라 적는데,
    Fig 7b 는 가장 가까운 조성에서 **≈0.17–2 S cm⁻¹** 을 보인다 — 정확히 **cm↔m 100×** 어긋남.
    어느 쪽이 오기인지 논문으로 판별 불가. **쓸 것은 (a) 6-decade 하강의 모양, (b) 붕괴 φ_AM, (c) 용량-σ_e
    동시붕괴 뿐.** 참고로 **우리 σ_e ≈ 1–3 mS cm⁻¹**(real_9 Stage-E 1.056–1.087 · SDCP SBE 1.979 / DBE 3.002)는
    그들 두 COMSOL 입력값 **0.017 < 1–3 < 17 사이**에 낀다 = 자릿수 정합(절대 일치 주장 금지).
  - ⚠ **DRT 정량값 없음.** τ 대역 배정(10⁻⁶–10⁻⁴ R_CEI / 10⁻¹–10⁰ R_ct / 10⁰–10¹ 확산)만 stated 이고
    **R 값 표가 없다** → 우리 v3-1 `eis_drt_ica.py` 의 **판독 양식 레퍼런스**로만 (앵커 아님).

- **★★★ [Ohno20RR] (`papers/ohno2020_interlab_ionic_conductivity_argyrodite.md`, ACS Energy Lett. 5, 910 — ⚠ SI 만 digest) — 위 "펠릿 밴드" 서열을 읽기 전에:
  같은 배치 Li₆PS₅Cl 의 연구실 간 폭이 그 서열 전체를 덮는다** (2026-09-25)
  - **stated (`Table S11`)**: Giessen 이 한 번에 합성한 Li₆PS₅Cl 을 8 랩이 각자 재니 **σ₂₅ 0.44–2.98 mS cm⁻¹ (1.8 ± 0.9)** · Ea 0.342–0.456 eV (0.391 ± 0.035).
    최댓값 = **측정 중 315 MPa** 가압셀 (G) · 최솟값 = Au 스퍼터·측정압 unknown (F). SI 의 해석 한 줄 = "측정 중 가압이 주 원인" (`Fig. S21`).
  - **DERIVED**: CV **50 %** (Ea 9 %) · 최대/최소 **6.7×** · 연구실 순위가 5 조성에서 일관 (Kendall W 0.745, p ≈ 0.0005) ·
    랩 오프셋 상수 하나가 조성 내 log-분산의 **72 %** 를 설명 = 무작위가 아니라 **프로토콜 계통오차**.
  - ⇒ 위 펠릿 앵커 **Bazzoun 1.02 · Minnmann/Kim 1.6 · Luan 2.0 · Lee 2.19 는 전부 이 한 배치의 연구실 간 폭(0.44–2.98) 안**이다.
    **그 서열을 재료·공정 차이로 읽지 말 것** — 성형압 · 측정 중 압력 · 전극 · 셀상수 · 상대밀도를 맞추지 않은 한 구분되지 않는다.
  - **우리 σ_grain 3.0** 은 이 분포의 **상단 끝** (G 2.98 과 같은 자리; 평균의 1.71×, z = +1.42). 라벨 두 갈래에 대해 이 논문이 주는 것:
    ⓐ **"grain interior" 라벨** (작업 브랜치 `se_material.py` 현행): 이 분포는 **total** 이고 입계·공극은 σ 를 깎기만 하므로
    (**우리 추론**) total ≤ grain ⇒ **이 분포로 3.0 을 기각할 수 없다.** SI 유일의 grain 추정 (F 의 −75 °C 이하 bulk/GB 분리 → 25 °C 외삽)
    은 **≈ 1.3–2.2 mS cm⁻¹ (digitized, TREND)** 로 3.0 보다 낮지만, **같은 배치 G 의 total 2.98 이 그 외삽보다 커서** SI 자체가 긴장 상태다.
    ⓑ **"µC 펠릿 고적층압 평탄" 라벨** (이 절 맨 위 [Cronau] SI 블록): Ohno 의 **가압셀 랩이 Cronau SI `Fig. S2c` µC-Li₆PS₅Cl 적층압 곡선 위에 얹힌다** —
    A (측정 중 50 MPa) **1.79** ↔ Cronau ~49 MPa 1.70–2.43 · C (75 MPa) **2.6** ↔ ~68 MPa 2.02–2.60 · G (315 MPa) **2.98** ↔ ≥146 MPa 2.88–3.46
    (DERIVED 대조 — Ohno 는 stated, Cronau 는 그 카드의 digitized; 다른 연구실·다른 배치·다른 성형압이라 **추세 일치**로만).
    ⇒ **두 독립 출처가 같은 압력–σ 관계**를 보인다: 3.0 은 "측정 중 고압에서 LPSCl 펠릿이 도달하는 평탄" 으로 읽는 것이 가장 자연스럽고,
    무가압·저압 랩 (0.44–2.14) 은 그 아래에 있다.
    ⇒ 어느 라벨이든 **각주 = 이 산포 + 측정압 조건** (카드 §7 · §9 에 초안 두 판). 라벨 선택 자체는 원장 SELF-51 몫.
  - (위 Luan 줄의 "**Cronau 단결정 3.0**" 에는 이미 ⛔ 정정 표시가 붙었다 — 이 절 맨 위 [Cronau] SI 블록. 이 블록은 그 판정과 같은 방향이다.)
  - frame[5]: 이 논문은 DEM·MPM 어느 절반도 아니다 — **두 솔버(접촉망 · STEP3 복셀 FV)가 공통으로 곱하는 입력**의 실험 산포다.
    절대 σ_ion 에는 공통모드로 들어가고, 같은 σ_grain 을 쓰는 상대비교에서는 상쇄된다.

- **★★ [Zhang23] (Joule 2023, `papers/zhang2023_pfib_multiscale_imaging_4d_thick_cathode.md`) — *유효 σ 를 아예 내지 않는* 최전선 4D 모델**
  (⚠⚠ 액체 LIB → **이온상 반전**: 그들 pore = 이온전도체 / 우리 SE 고체망 = 이온전도체):
  - ★★ **그들 파이프라인에 유효 전도도 출력이 없다.** σ_AM·σ_CBD·σ_e(전해액)를 **입력**으로 받아 3D-분해
    Newman 해 안에서 소비할 뿐, **σ_eff,ion·σ_eff,e 를 보고하지 않는다.** ⇒ **우리 이중 이산화(접촉망
    Kirchhoff+Holm **및** STEP3 복셀 FV)가 이 축을 통째로 앞선다.** frame[4] 교차검증 상대가 **아니다**
    (물리계가 다르고, 애초에 비교할 출력이 없다).
  - ★★ **σ_AM 앵커 불일치 — 200×** (전이 **가능**: AM 은 NMC811 로 동일, 전해질 무관):
    그들 **σ_AM = 5×10⁻³ S m⁻¹ = 5×10⁻⁵ S cm⁻¹ = 0.05 mS cm⁻¹** (SI ref [S2] Wang 2018, 혼합전도 층상
    LTMO 의 전자/이온 분리측정) vs **우리 STEP3 σ_AM_S = 1×10⁻² S cm⁻¹**, Stage 22.5 LOCKED 엔드포인트
    **10 / 5 mS cm⁻¹**. ⇒ **우리가 100–200× 높다.** 우리 값이 과대면 **σ_e 를 과대평가하는 방향**이다.
    ⚠ NMC 전자전도는 **SOC 의존이 크고 문헌이 수 자릿수 흩어진다** → **밴드로 다루고 감도 프로브로 검정**
    (CL-48 σ_VGCF 프로브와 같은 방식). Stage 22.5 엔드포인트는 **코퍼스 적합값이지 재료 실측이 아님**
    (CLAUDE.md A1 CLOSED 노트) → **폼은 건드리지 말고 STEP3 입력만 재조사.**
  - **σ_CBD = 700 S m⁻¹ = 7 S cm⁻¹** (균질 CBD 도메인, ε_CBD=0.5 미세공극이 전해액으로 참) vs 우리
    **σ_VGCF 100 S cm⁻¹**(CL-47 이 "유효 망 상수"로 재라벨) · **σ_SDCP 250**. **객체 정의가 다르다**
    (도메인 vs 섬유 재료값)이나, **우리 100 이 상당히 높은 쪽**임을 보여주는 외부 참조점. ⚠ 그들 단일 σ +
    ε=0.5 축약은 **우리 CL-47 이 σ_VGCF 에 대해 지적한 것과 같은 종류의 럼핑** — 비판이 서로 대칭이다.
  - ★ **우리 σ_e 밴드 위치는 이 논문으로 안 바뀐다** — 그들이 **전극 유효 σ_e 를 안 냈기 때문**이다.
    놓을 수 있는 배치는 `상 값(그들 CBD 7,000 mS cm⁻¹) ≫ 전극 유효 σ_e(우리 SBE 73 / PTFE 차단 54.6,
    문헌 Lee 2025 34 · Kim 2024 38.6–65.2) ≫ AM 상 값(그들 0.05)` 뿐. **CL-46 판정은 유지.**
  - ⚠⚠ **τ 비교 함정 (기록 필수)**: 그들 **flow tortuosity 1.54 / 1.49 / 1.53**(pristine/저전압/고전압, **사이클
    불변**)은 **공극상의 Stokes 유동 tortuosity**다 — Avizo 절대투과율 시뮬의 유속장에서 **Koponen 1996
    `τ_v = Σ|V|/ΣV_i`** 로 계산(등방 100 nm 복셀 리샘플). 우리 **SE 접촉망 τ 중앙 1.43(1.15–4.44)** 과
    **숫자는 가깝지만 상도 물리도 다르다**(유동 ≠ 확산 ≠ 전도). **"우연한 근접"으로만 기록하고 비교 주장 금지.**
    굳이 대응시킬 상대는 우리 **STEP3 pore-τ** 인데, 황화물 침대는 공극이 거의 닫혀 있어(closed-from-top
    99.2 % 사례) 값이 폭발한다 = **애초에 대응하지 않는 양**이다.
  - ★★ **퍼콜레이션 지표는 전이 가능** (기하량, 전해질 무관): 그들은 **CBD 연결성 맵에서 "최대 응집체가
    전체 CBD 의 몇 %"** 로 퍼콜레이션을 정량한다 — **슬러리 23.6 % vs 건식 57 %** (LNMO 후막, 2D PFIB 세그).
    **우리 f_perc / 최대 클러스터 지표와 정의가 같다.** ⇒ **우리 첨가제 침대(VGCF/SuperP/SDCP)에서
    "최대 탄소 클러스터 부피분율"을 표준 출력으로 뽑으면 이 값과 직접 대비 가능** (A4 감사에서 이미
    "carbon cluster 85개 + 99.4 % 연결"을 잰 적 있다 = 같은 종류의 양). **σ_e 이득을 퍼콜레이션 언어로
    설명하는 통로** → 백로그 후보.
  - **D_AM = 1×10⁻¹⁵ m² s⁻¹** (SI ref [S8] Geng 2022) vs 우리 STEP4 poly 기본 **3×10⁻¹⁴**, SC 밴드
    1.5×10⁻¹⁵–1×10⁻¹⁴ (`docs/ncm_sc_poly_electrochem_anchors.md`) ⇒ **그들이 우리 기본보다 30× 느리고**
    우리 SC 밴드 하단 근처다. **직접 대조 대상**(AM 고유값).
  - **C_s,max = 32,286 mol m⁻³** vs 우리 STEP4 c_max **63,104**(PyBaMM Chen2020 기계추출) — **~2배 차**.
    그들 값이 실사용 stoich 창을 이미 접은 값일 가능성이 있으나 **원문에 설명 없음** → 인용 시 주의.
  - ★ **Bruggeman 지수 p_electrolyte = 0** — 미세구조가 **명시 분해**돼 있어 균질화 보정이 필요 없다는
    선언이다(분리막만 1.5). **우리 STEP3 복셀 FV 도 같은 논리** ⇒ 우리가 Bruggeman 을 쓰지 않는 것에 대한
    **문헌 정당화 문장**으로 쓸 수 있다.

- **★★★ [Amin & Chiang 2016] (`papers/aminchiang2016_nmc_electronic_ionic_transport_vs_li.md`, JES 163 A1512) —
  위 Zhang23 항목이 남긴 열린 문장 *"NMC 전자전도는 SOC 의존이 크고 문헌이 수 자릿수 흩어진다 → 밴드로
  다루고 감도 프로브로 검정"* 을 **닫는 논문.  산포가 아니라 SOC 축이었다.**  (⚠ **AM 상 재료값**이지
  복합체 유효값이 아니다.  frame[4] 교차검증 상대가 아니라 **재료 입력 앵커**다.)**
  - **무엇을 쟀나**: 첨가제·바인더 없는 **단상 소결 펠릿**(340 MPa + 900 °C/12 h → **96–98 % 상대밀도**),
    **이온차단 Ag/NMC/Ag** 로 σ_e · **전자차단 Li/PEO/NMC/PEO/Li** 로 σ_ion·D̃.  EIS 호의 유효
    커패시턴스 **≈5 × 10⁻¹¹ F** 로 **grain(벌크) 응답임을 확인**(GB 아님) ⇒ 우리 코드 라벨
    `NCM811 **grain interior**` 과 **종류가 같다**.  조성은 **NMC333 · NMC532**(erratum: 523→532) — **811 아님.**
  - ★★★ **σ_e(x) @30 °C (digitized Fig 2c, ±0.05 dex; 축 캘리브레이션이 x=0.000/0.100/0.300/0.500/0.750
    으로 재현되고, Fig 2a·2b Arrhenius 를 독립 회귀해 30 °C 로 외삽하면 −5.73 / −7.30 이 **자릿수까지 일치**)**:
    | x | 0 | 0.10 | 0.30 | 0.50 | 0.75 |
    |---|---|---|---|---|---|
    | NMC333 (mS cm⁻¹) | **5.0 × 10⁻⁵** | 2.1 × 10⁻² | 6.1 × 10⁻¹ | 1.6 | **7.9** |
    | NMC532 (mS cm⁻¹) | **1.9 × 10⁻³** | 2.8 × 10⁻¹ | 9.9 × 10⁻¹ | 1.5 | **13.8** |
    ⇒ **측정 밴드 = 5.0 × 10⁻⁵ … 13.8 mS cm⁻¹** (x ≤ 0.75, 30 °C).  E_a **0.42–0.48 → 0.05–0.10 eV**
    (small polaron, Ni³⁺/Ni⁴⁺).  x = 0 → 0.75 상승배 **1.6 × 10⁵ (333) / 7.3 × 10³ (532)**.
  - ⛔⛔ **우리 σ_AM 판정 (불리 — 크게 적는다)**: `network_conductivity.py:53 SIGMA_AM_ELECTRONIC = 0.05
    S cm⁻¹` 의 코드 주석은 **`NCM811 grain interior, discharged`** 다.  그런데 **discharged(x=0) 실측은
    5.0 × 10⁻⁸ (333) / 1.9 × 10⁻⁶ (532) S cm⁻¹** ⇒ **우리가 2.7 × 10⁴ – 1.0 × 10⁶ 배 높다.**
    가장 관대하게 읽어 **충전 끝단(x=0.75) 최대 13.8 mS cm⁻¹ 과 대도 3.6× 위**이고,
    **100 °C 로 올려도(E_a 0.05/0.10 eV) 19.7 / 16.2 mS cm⁻¹ 까지밖에 안 간다** ⇒
    **측정 봉투 어디에서도 50 에 닿지 않는다.**  ★ **"NCM811 literature reference" 라벨은 사용 불가.**
  - ✅ **σ_S 10 / σ_P 5 mS cm⁻¹ (Stage 22.5 LOCKED · STEP3 생산값) 은 밴드 안** — 단
    **x ≈ 0.71 / 0.64–0.68 = 충전 끝단**.  ⇒ 정직한 서술은 *"corpus-calibrated endpoints; they fall inside
    the measured NMC band but only at the strongly delithiated (top-of-charge) end"*.
    (코드가 이미 `⚠ corpus-fit endpoints, NOT a Trevisanello measurement` 라 정직하게 적고 있다.)
  - ★★ **SOC 사다리 — 200×–10⁶× "산포" 가 하나의 단조 축으로 정렬된다** (⚠ 전부 DERIVED, 우리 Fig 2c
    로그보간, **조성 혼합이라 정렬용 눈금이지 그 논문 시료의 실제 SOC 주장 아님**):
    `A&C x=0 (5 × 10⁻⁵ / 1.9 × 10⁻³) → [Zhang23] 0.05 (x ≈ 0.07–0.15) → [Oh2026] σ_NCM 2.45 (x ≈ 0.56)
    → 우리 σ_P 5 (x ≈ 0.65) → 우리 σ_S 10 (x ≈ 0.71) → [Oh2026] σ_NCWA 13.7 (x ≈ 0.75 = 측정 상한)
    → 우리 σ_AM 50 (x > 0.75, 밴드 밖)`.  ⇒ **모델링 문헌의 NMC σ_e 는 거의 전부 충전상태 값이고,
    사다리 밖에 있는 것은 우리 50 하나다.**
  - ⚠ **조성 외삽 (811) 불가**: 이 논문의 유일한 레버는 Ni 0.33 vs 0.50 이고, **완전 리튬화에서 37.6×**
    (저자: *"Ni is … an active conduction site"*) 인데 **x ≥ 0.3 에서 그 우위가 소멸한다**(1.6× → 0.9×).
    ⇒ **방향 = UP(저-x 에서만), 크기 = 외삽 불가.**  ⛔ 절대값 전이 금지.
  - ✅✅ **우리에게 유리한 결과 하나 — "AM = 이온 절연" 가정의 실측 근거**:
    σ_ion(NMC333) = **9.1 × 10⁻⁹ S cm⁻¹ @51 °C** (Table II, stated) = LPSCl σ_grain 3.0 mS cm⁻¹ 의
    **1/(3 × 10⁵)** · Bazzoun 펠릿 1.02 의 **1/(1 × 10⁵)**.  ⚠ AM 은 51 °C, SE 앵커는 25 °C 라
    **RT 대비는 더 벌어진다 ⇒ 이 배수는 보수적 하한**.  전달수도 리튬화 상태에서 **t_e ≈ 0.95–0.998**
    (DERIVED) ⇒ **AM=전자망 / SE=이온망 상 배정이 실측으로 지지된다.**
  - ★ **σ_AM 감도 프로브 (사전등록 후보, CL-48 형식)**: `SIGMA_AM_ELECTRONIC` **0.05 → 0.0138 S cm⁻¹**
    (실측 최대) 로 σ_e **비**와 **절대값**의 이동을 잰다.  ⚠ **폼(Stage 22.5)은 건드리지 말 것** —
    솔버 σ_bulk 만 재조사.  CL-39 의 σ_VGCF ×1.44 결과(비 불변 ΔR=0.0036 / 절대 +39 %)는 **채널이 달라
    그대로 못 옮긴다** → 별도 프로브 필요.  σ_bulk 를 3.6× 낮추면 σ_e 사다리 전체가 움직이므로
    **원고 수치에 영향이 가는 변경 = 반드시 런 전에 등록.**
  - ⚠ 이 논문은 **NCM(r) GB 인자에 무관(silent)** 이다 — 소결체 **결정립 크기를 보고하지 않는다**.
    `trevisanello2021_…` 카드의 **오귀속 판정은 그대로 유지**된다 (그쪽은 결정성 축, 이쪽은 절대 밴드축).

- **★★★ [Wang 2018] (`papers/wang2018_lco_nmc_electronic_ionic_conductivity_vs_ni.md`, J. Power Sources 393, 75) —
  위 A&C 의 **Ni 함량 축 짝**이자, 리포에서 **NMC811 의 합성-그대로 σ_e 를 단상 펠릿으로 준 유일한 측정** (2026-09-25 신설).
  (⚠ A&C 와 같이 **AM 상 재료값** — frame[4] 교차검증 상대가 아니라 **재료 입력 앵커**.)**
  - **무엇을 쟀나**: 받은 그대로의 LCO·NMC333·532(MTI)·622·811(Battery500) 분말 → **SPS 800 °C · 40 MPa · 5 min (> 98 %)** →
    양면 **Ag paste 2단자(이온차단)** → **DC 분극 V–I_e 기울기** + **EIS Huggins 2-반원**.  −20…100 °C.
  - ★★★ **σ_e @20 °C (stated, p. 78 §3.3 · Fig 4f)**: LCO **5 × 10⁻⁸** · NMC333 **2.2 × 10⁻⁶** (⚠ 측정점은 실제 25 °C) ·
    NMC532 **1.3 × 10⁻³** · **NMC811 4.1 × 10⁻³ S cm⁻¹** · NMC622 는 본문 값 없음(Fig 4f 판독 ≈ 2.5 × 10⁻³).
    E_a,e **0.40 → 0.25 eV**.  4단자(저자: σ_e+σ_i) NMC811 **2.1 × 10⁻² @28 °C**.  ★ **4.1 × 10⁻³ 은 NMC811 이다** (NMC532 아님).
    NMC811·532 stated 값은 **논문 자신의 V–I 원자료(Fig S5·S7) + 시료 치수로 ±10 % 재현**된다 (DERIVED).
  - ✅ **우리 σ_e 판정 (A&C 보다 관대)**: STEP3 `AM_S` **1.0 × 10⁻² = 이 논문 NMC811(20 °C) 의 2.4×** · `AM_P` 5 × 10⁻³ ≈ 25 °C 환산값(1.03×) ·
    4단자의 0.48× ⇒ **"같은 자릿수 · 2단자–4단자 사이"** 까지 서술 가능.  **DEM 50 mS cm⁻¹ 은 상온 모든 값보다 2.4–12× 위**
    ⇒ A&C 의 "라벨 부적합" 판정은 **방향 유지, 크기만 10⁴–10⁶× → ∼10× 로 축소**.
  - ⚠⚠ **합성-그대로 σ_e 의 실험실 간 산포 10²–10³**: 30 °C 환산(DERIVED)하면 Wang/A&C = **NMC333 70× · NMC532 1000×**.
    A&C σ_e(x) 사다리에 올리면 Wang 532 ≈ x 0.53, 333 ≈ x 0.07 (정렬용) — 하나의 "약간 탈리튬" 으로 설명 안 된다.
    ⇒ **σ_AM 을 하나의 문헌값으로 "앵커" 했다고 쓰지 말 것** — 두 단상 펠릿 측정이 서로 10³ 어긋난다.
  - ⛔ **"NMC σ_e = 5 × 10⁻⁵ S cm⁻¹ (= 5 × 10⁻³ S m⁻¹)" 는 이 논문에 없다** — 위 Zhang23 항목의 σ_AM 귀속([S2] Wang 2018)은
    **원문으로 재현 불가**.  NMC811 은 −20…100 °C 전 구간 ≥ 7.6 × 10⁻⁴; 5 × 10⁻⁵ 근방은 **NMC333 의 100 °C** 뿐.
    같은 5 × 10⁻³ S m⁻¹ 가 ngandjong2021 · alabdali2023 에도 있어 **LRCS/Franco 계열 공통 입력의 계보**로 보인다 (원출처 미확인).
    ⇒ 위 A&C 사다리의 `[Zhang23] 0.05 (x ≈ 0.07–0.15)` 는 **"Wang 측정값" 이 아니라 "출처 불명 모델 입력"** 으로 읽을 것.
  - ✅✅ **"AM = 이온 절연" 가정은 흔들리지 않는다**: 이 논문은 Ni-rich σ_i **∼10⁻³ S cm⁻¹ (NMC811 6.3 × 10⁻³ > LPSCl)** 를 주장하지만
    ① 자기 CV D̃ + Nernst–Einstein → **가동 Li⁺ 가 격자 Li 의 3–20배 필요**(불가능, NMC333 만 통과)
    ② 자기 DC 평탄부(총 전도 4.3 × 10⁻³)보다 σ_i 가 커서 **자기 데이터와 모순**
    ③ A&C 전자차단 셀 σ_ion ∼10⁻⁸ 과 **10⁵–10⁶×** ④ 같은 NMC811+LPSCl 복합양극에서 **σ_eff,ion 이 f_CAM ↑ 에 따라 감소**(Bazzoun).
    ⇒ **σ_i 는 전부 인용 금지.**  σ_ion(AM) 의 근거는 여전히 **A&C**.
  - ★ **σ_AM 감도 프로브 격자 갱신 제안**: A&C 항목의 0.05 → 0.0138 에 **NMC811 합성-그대로 4 × 10⁻³** 을 더해
    `{5 × 10⁻², 1.0 × 10⁻², 4 × 10⁻³}` — 우리 DEM 값 · STEP3 값 · 2단자 합성-그대로 값을 한 번에 덮는다 (⚠ 사전등록 후).

- **★★ Alabdali 2023 (`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`) — 같은 그룹 선행편.  σ_e 를 *절대값*으로
  주는 드문 문헌이고, 위 Weitze 항목의 열린 질문(σ_CBD 얼마?)에 **숫자를 준다**.**
  - **입력 (stated)**: **σ_AM(NMC622) = 0.005 S m⁻¹** · **σ_CBD = 15.93 S m⁻¹** [refs 36–38].
    ⇒ **σ_CBD/σ_AM = 3186배** ⇒ **그들 δ_e 는 사실상 *CBD 망* 관측량**이고 AM 전자경로는 죽어 있다.
    우리 Stage 22.5 σ_e 는 **φ_AM⁴ = AM backbone** 관측량 ⇒ **같은 이름의 양이 서로 다른 상을 재고 있다.**
  - **출력 (digitized, Fig 4a)**: δ_e = **2.43 → 3.27(최대, 압연 30 %) → 1.63 S m⁻¹** = **24.3 → 32.7 → 16.3 mS/cm**.
    ★ **밴드 배치**: `그들 16–33 < 실험 34–65 (Lee 2025 34 · Kim 2024 38.6–65.2) ≲ 우리 54.6(PTFE 차단)–73(PTFE 미표현)`
    ⇒ **두 모델이 실험을 아래·위에서 감싼다.**  방향 설명 3가지 = ① **바인더 규약이 정반대**(그들: SBS 를
    *도전상 CBD 안에* 녹임 / 우리: PTFE 를 절연 또는 차단) ② **AM 전자경로 사망**(σ_AM 0.005 S/m)
    ③ **격자**(그들 voxel 미보고).  ⇒ **정확도 비교가 아니라 규약 대조로만 인용**.
  - ★★ **위 Weitze 항목에 대한 교차-보강 (DERIVED, ours)**: Weitze 는 σ_e 를 **CBD 벌크=1 로 정규화**만 하고
    σ_CBD 절대값을 안 준다(그래서 "우리 밴드에 앉으려면 σ_CBD ≈ 30–65 S/cm 필요"라는 역산이 열려 있었다).
    **같은 그룹의 이 선행편이 실제로 쓴 값은 15.93 S m⁻¹ = 0.159 S cm⁻¹** — 필요값의 **1/190 ~ 1/410** 이다.
    Weitze 가 같은 값을 썼다면(⚠ Weitze 본문에 명시 없음, 다만 **GeoDict 방법 자체를 ref [16]=이 논문에 위임**한다)
    Weitze 의 절대 σ_e ≈ 1.15×10⁻³ × 0.159 S/cm ≈ **0.18 mS/cm = 실험 밴드의 1/190~1/360**.
    ⇒ **"그들 σ_e 가 우리 밴드 안"이라고 쓰지 말라**는 위 경고가 **숫자로 뒷받침된다.**
    ⚠ 어디까지나 *조건부 추론*이다 — Weitze 의 σ_CBD 가 실제로 무엇인지는 **여전히 미확인**.
  - ★ **이온축**: τ_g = **10.2(0 %) → 5.15(30 %) → 2.21(50 %)**, D_eff = 0.21 → 5.25 (그림 축 `dm² s⁻¹`, 물리적으로
    성립 안 함).  **DERIVED(ours) 해독**: τ=√(η/D_eff) 에 Fig 3b/3c 의 **η ≈ 22 %(건조) / 26–28 %(50 %)** 를 넣으면
    **찍힌 τ 를 소수 첫째자리까지 재현**(10.24 / 2.21–2.31) ⇒ **플롯된 D_eff 는 벌크 대비 %** 다.
    ⇒ **formation factor D_eff/D_SE = 0.21 % → 5.25 %**.
  - ★ **CL-26 규율(intrinsic σ 맞추고 비교) 두 번째 적용**: Bazzoun 실측 formation factor **0.134**(=0.137/1.02) 대비
    **50 % 압연조차 1/2.6**, 건조 상태는 **1/64**.  원인 후보 = **φ_SE ≈ 22 vol%**(Bielefeld 이온 percolation 하한
    25 % *아래*) + **SE 가 굵다**(⌀1–8 µm, AM:SE 지름비 2.5 — 우리 12:4:1 의 12 와 대비) → 목이 길고 성기다.
  - ⚠⚠ **격자수렴·시드·오차막대가 전부 없다** — voxel 크기조차 미보고, 압연도당 1런, Fig 3·4 무오차막대.
    우리 SR-01 실측(vox 0.4→0.25 에서 σ_e 비 **+42.15 → +8.49 %** — ⛔ 철회 계열, 원장 `CL-24` · σ_ion 비 **부호 반전**)에 비추면
    **그들 δ_e·τ_g 절대값에는 정량화되지 않은 격자의존이 남아 있다**(우리 판정).
  - ★ **실행 가능한 대조 (frame[4], 소재 전이 없음)**: 그들은 **상별 σ·조성·porosity 를 전부 공개**했다 ⇒
    우리 `voxel_conductivity.py`/`step3_sigma.py` 로 **같은 φ·같은 σ 의 합성 침대**를 만들어 δ_e 자릿수를
    재현해 보는 **복셀 솔버 외부 대조**가 가능하다.  ⚠ 구조 파일은 비공개 → **"같은 조성·같은 σ 에서 같은
    자릿수인가" 수준**까지만.

- **★★ Zhang 2026 (`zhang2026_dryprocess_electrode_architecture_cell_level`, *Nature Energy*,
  DOI 10.1038/s41560-026-01981-3) — σ_e 를 *숫자로 내지 않으면서* σ_e 축의 지배 descriptor 를 실측으로 특정한 편.**
  ⚠⚠ **chemistry 게이트 = 액체계 LIB** (본문+SI 전수 grep: sulfide/argyrodite/LPSCl **0회**) ⇒ **FORM/METHOD-ONLY**.
  **이온상이 반전**돼 있다 — 여기서 이온을 나르는 것은 **공극 속 액체**다.
  - **① 헤드라인 (stated)**: PFIB-SEM 대면적 단면에서 **최대 연결 CBD 클러스터 = 건식 61.2 % vs 슬러리 17.1 %**
    (전체 CBD 화소 대비, **3.58배**).  그런데 **두께방향 CBD 균일도는 건식이 오히려 나쁘다**(std **1.15 vs 1.00 %**).
    ⇒ 논문 원문: *"uniformity alone does not capture conductive network efficiency; **CBD connectivity is the
    primary determinant of effective electronic percolation**."*
  - ★★★ **② Source Data(xlsx, SI Fig 11 원수치) 재분석 — 논문 본문에 이 숫자가 없다.
    ⚠ 이 집계는 2026-08-11 세션이 이미 했고, 이번 원문 대조로 *삼중 일치*했다** (재유도 불필요):
    3D 토모 **슬라이스별** 최대 percolating CBD 분율 = 슬러리 **0.3836 ± 0.1383 (n = 135)** ·
    건식 **0.5359 ± 0.0985 (n = 121)** (모집단 sd) ⇒ **평균비 1.397** · **중앙값비 1.61** ·
    **sd −28.8 %** · **CV 0.360 → 0.184 (절반)** · **Cohen d ≈ 1.25**.
    z-깊이 **33.75 / 30.25 µm** (250 nm 슬라이스) ✓ 본문 "~30 µm" ⇒ **n 이 다른 것은 깊이가 다르기 때문**(슬라이스를 버린 게 아니다).
    자기상관 **lag-1 r = 0.567 / 0.663**, τ_int **5.11 / 6.86** ⇒ **n_eff 26.4 / 17.6**
    ( = `docs/plan_vgcf_ptfe_coupling_20260811.md` §1-(b) 의 **Codex CR-04 값과 소수 첫째 자리까지 동일**).
    ⇒ ★ 원시 n 으로 계산한 Welch **t = 10.19 는 표준오차 기준 ≈ 2.4배 낙관적**이다.
    ⚠⚠ **그래도 t 를 유의성 검정으로 인용하지 말 것** — workbook 에 **독립 재구성 수·시료/볼륨 ID 가 없어**
    어떤 ESS 를 써도 *공정 수준* CI 가 되지 않는다 (CR-04).  **AR(1) 민감도 구간 `[1.19, 1.64]`** 까지가 한계.
    안전한 문장 = *"두 슬라이스 계열에서 평균·중앙값·경험적 순위의 **방향이 일치한다**"*.
    ⚠⚠ **`1.397` 과 `3.579` 를 "관측창 의존 밴드" 라고 쓰지 말 것** (**Codex CR-05 로 철회된 표현**).
    둘은 **집계 함수와 선택 위치가 다른 두 통계**다 — `1.397` = **전 슬라이스 기술평균비**,
    `3.579` = 저자가 **골라 제시한 representative connectivity map 의 비**.
    (원자료에서 **17.1 % 는 슬러리 분포 최하단 근처(min 0.163), 61.2 % 는 건식 상단(p75 0.587 위)** — 원문 대조로 재확인.)
    **둘 다 calibration/validation bound 가 아니다.**  나란히, 각자의 정의와 함께만 적는다.
    ★ **원문 대조가 새로 더한 것 3건**:
    (a) **30 µm 축은 전극 두께(~105–125 µm)를 담을 수 없다** ⇒ 슬라이스는 **밀링 방향의 평행 단면**이고
        **대응(paired) 비교가 원리적으로 불가** — 계획서의 추론(*"독립 밀링 볼륨, 공통 index 상관 −0.03"*)이 기하로 확인된다.
    (b) **SI Fig 11 은 바이올린 플롯이고 슬러리 분포가 육안으로 이봉(bimodal)** (~30 % · ~50 % 두 로브) ⇒
        평균 > 중앙값의 *이유*이자, 단면 한 장이 어디에도 착지할 수 있다는 시각적 근거.
    (c) `Normalized_Largest_Fraction` 의 **정규화 분모가 SI 어디에도 정의돼 있지 않다** (캡션 전수 확인) ⇒
        본문의 "of total CBD pixels" 와 **같은 양이라는 진술이 없다** ⇒ **검증 게이트로 쓸 수 없다**.
    ⚠ 덧붙여 **분할 파이프라인이 둘**이다 (2D = Fiji Weka + MATLAB 8-이웃 / 3D = Avizo 딥러닝 + opening).
    ★ 이 사례의 교훈은 우리 **SR-01 이 자기 자신에게 적용한 규율**(vox 0.4 헤드라인 +42.15 % → 조이면 +8.49 % — ⛔ 철회 계열, 원장 `CL-24`)과
    같은 종류다 — **"헤드라인 배수는 그것을 만든 집계 함수·선택 위치와 함께 적는다."**
  - ★★ **③ 접촉저항을 *어느 솔버에서도* 다루지 않는다** (우리 관심축의 정면):

    | | **CGMD** | **COMSOL** |
    |---|---|---|
    | 섬유–섬유 접촉이 객체인가 | **그렇다** (LJ) | **아니다** (CBD = 균질 연속상) |
    | 전기전도를 푸는가 | **아니다** | 그렇다 |
    | ⇒ 접촉저항 | 정의 자체가 없다 | **융합돼 삭제** |

    ⇒ **"섬유가 이산적인 곳에서는 σ 를 안 풀고, σ 를 푸는 곳에서는 섬유가 없다."**
    우리 `network_conductivity.py` 의 **접촉당 Holm 협착 R = 1/(2σ r_c) + Kirchhoff** 는 그들 어느 단계에도 없다.
  - **④ σ 입력 (stated, Supplementary Table 7)**: **σ_CBD = 700 S m⁻¹ = 7 S cm⁻¹** · **σ_NMC = 5×10⁻³ S m⁻¹**
    (비 **1.4×10⁵**).  ⚠⚠ **`zhang2023` Joule Table S3 과 완전히 같은 두 수**(같은 그룹, 3년 간격, refs Chen 2010/2017)
    ⇒ **문헌 앵커를 셀 때 2개가 아니라 1개다.**  "두 논문이 서로를 뒷받침한다"고 쓰지 말 것.
  - ★★ **⑤ 우리 CL-47 규약과의 접점 (DERIVED, ours)**: 탄소:바인더 **5:2 (질량)** ⇒ CBD **고체** 중 탄소 **73.3 vol%**.
    Bruggeman(σ_CBD = σ_C·φ_C^1.5)으로 탄소상 σ 를 역산하면 CBD 나노공극 **0 / 30 / 50 %** 에서
    **11.1 / 19.0 / 31.5 S cm⁻¹**.
    ⇒ 우리 생산 **σ_VGCF = 100 S cm⁻¹** 의 **1/3 ~ 1/9**, CL-47 이 확정한 **VGCF 분말 문헌값 83** 의 **1/2.6 ~ 1/7.5**.
    ★ **판정 = "우리가 틀렸다"가 아니라 "같은 인식론의 다른 눈금"**: 두 모델 **모두 복셀/메시 융합으로
    섬유–섬유 접촉저항을 삭제**하고 그 결손을 상수 하나에 lumping 한다 (CL-47: *"DEM E_eff 18배 연화와
    같은 인식론, frame[2]"*).  다만 **그들 쪽 앵커가 *실측 CBD 필름*이라 더 강하고, 값은 더 보수적**이다.
    ⚠ **객체가 다르다** — 그들 CBD 에는 **바인더 + 나노공극이 이미 포함**돼 있고, 우리 VGCF 상에는 없다
    (PTFE 는 별도 상, `sigma_ptfe` 기본 0).  같은 표에 놓을 때 **반드시 이 문장을 붙일 것**.
    ⇒ **CL-47 서술 정밀화**: "우리 100 이 문헌 융합-규약의 *중앙*" 이라고 쓰면 **과하다** →
    **"문헌 융합-규약 σ_carbon 은 대략 10–100 S cm⁻¹ 대에 흩어져 있고 우리는 그 상단에 있다."**
    (⚠ CL-47 의 결론 자체 — 우리 100 은 옹호 가능한 유효 망 상수 — 는 **유지**된다.)
  - ⛔ **⑥ σ_eff 를 한 번도 내지 않는다.**  COMSOL 은 **전류밀도 필드**(log₁₀ J, −10…+10 A m⁻²)와
    **입자 평균 전류밀도**(건식 **4.6×10⁻⁵** vs 슬러리 **1.0×10⁻² A m⁻²**, **217배**)만 낸다.
    ⇒ **우리 σ_e 절대값(54.6–73 mS cm⁻¹)과 숫자로 만날 수 없다.  descriptor 로만 만난다.**
  - ⚠ **⑦ 메시가 진짜 3D 가 아니다** — Methods 원문 *"by **stacking two identical images together**"*
    ⇒ **2D 단면의 z-압출**(Iso2Mesh, ~5 M 사면체).  연결성이 논지의 핵심인데 **면외 연결이 인위적으로 완전**하다.
    (우리 판단: 두 전극 모두를 구제하되 원래 더 끊긴 슬러리를 더 많이 구제 ⇒ **콘트라스트 축소 = 보수적** 방향일
    가능성이 크나 **미검증**.)
  - ★ **⑧ 즉시 실행 가능한 대조 (신규 지표)**: 우리 STEP3 는 이미 연결성분을 계산한다
    (rnm_sigma 연결성분 제한 수정, 2026-07-22).  **탄소상 최대 연결성분 / 전체 탄소 복셀**을 SBE vs DBE 로 내면
    **그들과 같은 종류의 양**이 생기고, 우리 σ_e 이득(구 스탬프 규약 — 값은 원장 `CL-33` 에만 · status `hold` · ⛔ 인용 금지)이 **부피 때문인지 연결성 때문인지**
    를 가르는 **교차확인 축**이 된다 (CL-44/45 판정 = "주된 원천은 새 도체 부피"의 독립 확인).
  - ⚠ **⑨ 이온축은 τ 한 개뿐**: **TauFactor τ = 건식 2.49 / 슬러리 2.87**, porosity **미보고**.
    ★ **규약 역판정 (DERIVED, ours)**: 그들이 말한 **"~33 % D_eff 증가"** 는 **오직 `D_eff ∝ ε/τ²` 로만 재현**된다
    (**+32.9 %**); TauFactor 자신의 규약 `D_eff = ε·D/τ` 로는 **+15.3 %** 다.
    ⇒ **한 논문 안에서 τ 규약이 미끄러졌다** (또는 표기된 값이 √τ_factor 다).  논문은 이 구분을 하지 않는다.
    ★ **우리 τ_Laplace/τ_Dijkstra/τ_geo 삼중 규약 경고의 외부 사례** — 원고에서 τ 를 쓸 때마다
    **관계식을 같은 줄에 적는다**를 규율로 굳힐 근거.
    ⚠ 같은 그룹 `zhang2023` 은 같은 소재계에서 **flow τ = 1.54** 를 냈다 (**1.9배 차** — 정의가 달라 **비교 금지**).

- **★★ Gonzalez & Cuitiño 2012 (`gonzalez2012_nonlocal_contact_confined_granular`) — 역학 논문인데
  *전달 축에* 두 개의 직접 시사를 준다** (본체 판정은 §A).
  - **(a) 같은 겹침에서 접촉반경이 커진다.** 그들 식 (8)+(10) 을 합치면 **`a = √(R*(g + g_NL))`**,
    즉 **`a / a_Hertz = (1+Δ)^{1/3}`** (⚠ **DERIVED, ours** — 논문에 이 형태로 적혀 있지 않다. 단 식 (8)·(10)·(16)
    의 대수적 귀결이라 새 가정 없음).  **Holm `R = 1/(2σ r_c)` → 컨덕턴스 ∝ r_c** 이므로
    Δ = 6.1 / 14.7 / 23.1 / 50 / 200 % → **σ 기여 +2.0 / +4.7 / +7.2 / +14.5 / +44 %**.
    ★ 우리 σ_ionic 폼의 **`cov^{1/2}`** 와 정확히 같은 지수로 들어간다(면적 `(1+Δ)^{2/3}` → `√cov` 는 `(1+Δ)^{1/3}`)
    ⇒ **새 항 없이 곱셈 인자 하나**로 흡수된다.
    ⚠⚠ **그렇다고 지금 곱하지 말 것**: ① **Stage-E(Tabor+volume)가 이미 면적을 위로 밀고** `min(caps)` 천장
    (`network_conductivity.py:240-264`)이 걸려 있어 **이중계상 위험**; ② Δ 는 **탄성값**이라 접촉이 항복해
    압력이 H 로 캡되면 관계가 바뀜; ③ Δ 는 **접촉 배치 의존**이라 평균 하나로 곱하면 분포를 지운다.
  - **(b) ★ 겹침 0 에서도 하중을 받는(=전도하는) 접촉이 생긴다.** 그들 식 (13)–(14): 네 개의 횡하중(θ=π/2)만으로
    **`g = 0` 인데 `P = (n_H/n_NL^{3/2})F^{3/2} > 0`** — *"Hertz theory predicts P = 0 for this configuration,
    regardless the value of F."* 기전 = **포아송 팽창으로 z-극이 닿는다**.  Algorithm 1 의 활성 판정도
    **`g + g_NL > 0`** 이라 **g < 0(기하 갭)인 쌍도 활성**이 될 수 있다.
    반대 방향도 있다 — Fig 12: **압축성 비드의 close-packed 배치에서는 수평 이웃 사이에 틈이 생긴다.**
    ⇒ ★ **우리 Kirchhoff 망은 `δ > 0` 로 접촉을 센다.  양방향 모두 우리 규약과 어긋날 수 있다.**
  - **★ 즉시 실행 가능·비용 ~0 (P0)**: 기존 LIGGGHTS 덤프(`pair/gran/local` 접촉덤프)만으로 접촉마다
    양쪽 입자의 다른 접촉력 `P_i`·각도 `θ_i` 를 뽑아 그들 식 (5) 로 `g_NL` 을 **1회 계산**하면
    ① Δ 의 **히스토그램**(평균 아님) ② `(1+Δ)^{1/3}` 분포 = 우리 Holm σ 보정의 **상한**
    ③ **`g ≤ 0` 인데 `g + g_NL > 0` 인 쌍의 개수** = 우리가 **놓치고 있을 수 있는 접촉 수**
    ④ **AM-쉴딩된 SE 접촉 vs pure-SE 접촉**의 Δ 대비(= 배치 의존성의 우리-특이 측정) 를 낸다.
    **DEM 재실행 0 · 코드 변경 0.**  ⚠ **사전등록 후 실행**하고, 결과는 **측정 서술**로만 쓴다(보정 적용은 별건).
  - ⚠ **부호가 배치에 따라 바뀐다** (⚠ **DERIVED, ours** — 단 논문 식 (11)·(14) 특례로 대수 검증됨):
    각도 가중 `W(θ,ν) = (1+ν)[−2(1−ν) − 2(1−2ν)s + (7−8ν)s²]/s`, `s = sin(θ/2)` 는
    **θ > θ\* 에서 양(뻣뻣), θ < θ\* 에서 음(무름)**, `θ\* ≈ 88.2°(ν=0) … 70.5°(ν=0.5)`, ν=0.37 → **77.6°**.
    등방·등력 가정의 입체각 평균은 **ν=0.5 에서 정확히 0, 그 아래에서 음수**.
    논문의 모든 배치가 Δ > 0 인 이유는 **평형 구속**(나머지 힘들의 합력이 반드시 접촉 법선의 반대쪽 = 큰 θ)이다.
    ⇒ **보편 배수가 아니다.**  bimodal AM-rich 침대에서 큰 강체 AM 사이에 낀 SE 접촉의 각도분포는
    1D 사슬과 전혀 달라 **Δ 를 그대로 옮기면 안 된다.**

- **★★ Patil 1987 (Synth. Met. 20, 151 — self-doping 원전) — 우리 `σ_e(SDCP)=250 S/cm` 의 출처 검증 = 판정 "지지하지 않음"**
  (digest `papers/patil1987_self_doped_conducting_polymers.md`; ⚠ **비-argyrodite·비-배터리** — 개념/시편규약 전용):
  - **이 논문이 주는 σ 전부** (본문 §3(c) **평문 다섯 문단**, 표·그림 없음): **4-probe · 용액 캐스팅 필름
    1.4–9 µm(Dektak) · 기판 사전증착 Au 접점 · 물에서 캐스팅 · in air** →
    **as-cast(자기도핑만) ≈1×10⁻² S/cm** · **NOPF₆ 포화 도핑 Na 염 ≈10** (≈10³배) · **Br₂ 증기 ≈1** ·
    **산(H)+NOPF₆ 1–10** · **완전 건조 필름은 전부 더 낮음(수치 없음)**.
  - ★★ **판정: 밴드 비교가 성립하지 않는다** — 그들 소재는 **3-알킬술폰산염 폴리티오펜**(P3-ETS/P3-BTS)이고
    **3,4-ethylenedioxy 브리지가 없다**.  우리 SDCP 는 **EDOT 계 S-PEDOT**(ether 링커 + methyl 분지
    alkyl-술폰산, `docs/sdcp_master.md` §1.1) ⇒ **다른 계열의 σ 를 옮기는 것**.  "250 이 밴드 위/아래"
    라는 문장 자체를 쓰지 말 것.  **성립하는 유일한 판정 = "이 인용문헌은 250 을 지지하지 않는다"**
    (반박도 하지 않는다 — 다른 재료라서).
  - ⚠ **VGCF 교훈(CL-47)의 방어가 여기서는 안 통한다.**  VGCF 는 [분말 83 ↔ 단섬유 1e4] 2자릿수 차가
    **전부 접촉저항**이라 복셀 융합과 짝지어 "낮은 쪽(분말급 100)" 을 고르는 것이 정합적이었다.
    SDCP 는 이 논문 값이 **연속 캐스팅 필름 = 접촉저항이 애초에 없는 쪽**(= VGCF 의 "단섬유" 자리)인데
    **그 값조차 10 S/cm** 이고 우리는 **250** 을 쓴다 ⇒ **"우리 값이 두 밴드 중 낮은 쪽" 논거가 없다.**
  - ⚠ **범주 라벨 정합성 (`docs/sdcp_manuscript_anchors.md` §범주 비대칭 갱신 대상)**: 그 문서는
    **"σ_SDCP 250 = 재료 앵커, σ_VGCF 100 = 유효 망 상수"** 라는 비대칭을 선언한다.  **재료 앵커라고
    부르려면 재료 측정 출처가 있어야 하는데, 지금 인용 중인 문헌이 그것을 주지 않는다.**
    ⇒ 둘 중 하나로 정리: **(a)** EDOT 계 자기도핑 고분자의 **시편규약 명시 실측**을 새로 확보해 승격,
    또는 **(b)** **"유효 규약값" 으로 재라벨** + **σ_SDCP 민감도 스윕으로 결론 방어**.
    ★ (b)의 재료는 이미 있다 — `σ_SDCP {15/50/150/1500}` 스윕(2026-07-15).
    ⚠ **단 그 스윕은 vox 0.4 µm 점-스탬프 시대 = CL-24 인용금지 계열의 격자** → **구-스탬프 vox ≤ 0.15
    에서 재실행해야 인용 가능**.
  - **σ_ion 은 n/a** — 이 논문에 **이온전도도 측정이 한 건도 없다** (EIS·수율·확산 전무).  주는 것은
    **정성 한 줄**뿐: Scheme 1 의 이동 대이온이 **H⁺ / Na⁺ / Li⁺** 로 명시돼 있고 §1 이 H⁺ 를 "가장 작고
    가장 이동성 큰 이온" 이라 부른다 ⇒ **"SDCP 를 이온 절연체로 두지 않는다" 의 개념 근거**로만 사용.
    ⚠ 내부 불일치 기록: 사용자 현행값 **0.62 mS/cm** vs 코드 기본값 `--sigma-ion-sdcp 0.001` = **1 mS/cm**
    (help 가 "⚠F1 hook" 라 라벨) — **어느 쪽이 정본인지 확정 필요**.  이 논문은 어느 쪽도 지지/반박 안 함.
  - ✅ **살아남는 인용 (원고 R18 은 안전)**: ① **자기도핑 정의**(공유결합 상대이온 + H⁺/Li⁺/Na⁺ 방출,
    Scheme 1) ② **술폰산을 고른 이유** — 카복실산은 pKa≈5 로 **pH 1–6 한정**, **술폰산은 pH 1–14 무관**
    ③ **외부 도핑의 약점** — 대이온 고체확산이 "**often the rate-limiting step**" ④ **"곁사슬·술폰산기가
    공액 골격의 전자구조를 유의미하게 바꾸지 않는다"**(Fig 1: 에스터/Na염/산 3형태 스펙트럼 동일)
    = 우리 "backbone 은 PEDOT 그대로" 전제의 **가장 오래된 실험 근거**.
  - ⚠ **as-made 는 사실상 중성이다** — ESR Curie 카운트 **1 spin / 1500 monomer**(≈1/6000 backbone C).
    높은 σ 는 **외부 도판트(NOPF₆/Br₂)** 나 **전기화학 산화** 후에만 나온다(예외: 강산 전해질에서의 자발
    도핑, Fig 5 — 그것도 전해질 필요).  우리 `sdcp_master.md` §3.2 "doped 가 실물 기본 상태" 는 **현대
    S-PEDOT 실물 Raman/UV-Vis 근거**라 **직접 반박은 아니지만**, "다른 계열에서는 자기도핑만으로 폴라론
    농도가 낮았다" 는 사실은 기록해 둘 것.
  - ⚠ **수분 의존**: 보고된 σ 는 **함수(含水) 필름** 값이다 — "removal of all the water … **inhibits the
    generation of free carriers**".  우리는 **건식 ASSB** ⇒ 값을 옮기면 **환경까지 틀린 값**을 옮긴다.
  - ⚠ **저자들 자신이 "preliminary" 라 명시**하고 **온도·도핑수준·시료수·오차·분자량이 전부 미기록**
    ⇒ **자릿수 인용만**.  안정성 데이터는 **CV 한 장**(+0.1~+1.2 V vs Ag/Ag⁺, 100 mV/s)뿐 —
    **"자기도핑이 안정성을 개선한다" 의 근거로 쓰지 말 것.**
  - ⚠ **서지 정정**: 원고 참고문헌 [35] 의 **4인 목록(Patil·Ikenoue·Wudl·Heeger)은 이 Synth. Met. 논문이
    아니라 자매 JACS 109 (1987) 1858 의 것**.  Synth. Met. 20, 151 은 **7인**
    (Patil, Ikenoue, **Basescu, Colaneri, Chen**, Wudl, Heeger).  메커니즘·Scheme 1·pH-무관 논거는
    **Synth. Met. 쪽**에 있으므로 R18 이 메커니즘 인용이면 **Synth. Met. + 7인**이 맞다.

- **★ Koo 2026 #275 (Joule 10:102392, NCMA/흑연·액체 dry) — SI 전수 보강 2026-09-03 (`papers/koo2026_swcnt_sheath_thick_electrode.md` §11)**:
  A14 sheath 배선의 원 논문.  SI 전수로 **σ 측정의 "조건"** 이 처음 확보됐다 (조건 없는 값을 앵커로
  쓰다 데인 CL-47 재발 방지).
  - **분말 σ_e 는 압력 함수다** (MCP-PD51, 펠릿 **16/32/48/64 MPa** = 5/10/15/20 kN, Ø≈20 mm):
    NCMA+CB(99:1) 0.017→0.067 S/cm vs SWCNT-wrapped 0.135→0.205 S/cm ⇒ **비가 7.9× → 3.1× 로 단조 감소**
    (디지타이즈, TREND).  본문 헤드라인 "3-fold" 는 **최대압축 값**이다.  ⇒ ★ **도전망 이득은 가압할수록
    줄어든다**(discrete carbon 도 접촉이 강제됨) — 우리 300 MPa 침대로 옮길 때 이 계열 이득은 **저압
    끝이 아니라 고압 끝**으로 읽어야 한다.  ⚠ 그들 최대 64 MPa → **300 MPa 외삽 금지.**
  - **전극 σ_e 는 in-plane 시트 표면 측정** (HIOKI RM2610 다중프로브, Fig S15): CB-dry 42.5 / CB-wet 19.5
    / SWCNT-wet **2.8** / SWCNT-dry 5.7 Ω·cm (디지타이즈).  ⚠ **외부 가압·온도·시편 부착 상태 전부
    미기록** = "조건 미기록" 라벨 필수.  ★ **SWCNT-wet < SWCNT-dry** — 전극저항 단독으로는 wet 이 이긴다
    (승부는 밀도 4.0 vs 3.8·두께·수명에서 갈렸다) = "연속 sheath 가 모든 축에서 1등"은 **아니다**.
  - ★★ **그들 digital-twin 의 σ_s 입력은 "활물질" 라벨인데 값은 전극 시트 측정치다**: Table S6
    5.13 S/m [WP] = 1/(19.49 Ω·cm), 17.78 [DPS] = 1/(5.63) — Fig S15 와 **정확히 역수**.
    ⇒ **CL-47 과 같은 범주 비대칭(라벨=재료, 값=유효 망 상수)을 문헌 최상급 digital-twin 도 한다**
    = 우리 σ_VGCF 유효-망-상수 규약의 방어 근거.  ⚠ 그 결과 Fig S23e 의 "Exp vs Sim 일치"(Sim/입력
    0.91–0.94)는 **독립 검증이 아니라 거의 자기일관 검사** → **formation factor 앵커로 쓰지 말 것**
    (CL-26 의 intrinsic-σ 미정합 함정과 같은 계열).
  - **이온 축은 실측이 없다** — τ 2.31/1.28 · D_eff 2.5× 는 전부 토모+GeoDict 시뮬이고 σ_ion 측정·
    EIS-TLM 분해가 없다.  ⇒ **우리 σ_ionic 앵커로 가져올 것 0** (앵커는 Minnmann/Bazzoun/Kim2025 그대로).
  - ★★ **D_eff 이득은 τ 가 낸 것이지 ε 이 낸 게 아니다**: SWCNT-dry 는 **더 조밀**한데(ε 16.1 % vs
    22.3 %, 밀도-기반 규약 ε = 1 − ρ_el/ρ_mix) 수송이 낫다.  우리 산술로 Eq 1 을 닫으면
    (0.175/0.23)×(2.31/1.28)² = **2.48** ≈ 본문 "almost 2.5×" ⇒ **τ² 이 +226 %, 낮은 ε 이 −24 %**.
    본문의 "and high porosity" 는 그들 자신의 값과 어긋나는 수사다.  ⇒ ★ **"밀도↑ ⇒ 수송↓" trade-off 를
    morphology 로 깬 사례** = 우리 CBD morphology 축(SuperP/VGCF/sheath)이 노리는 바로 그 자유도.
  - ★★ **과전압 분해(Fig S27, 2C)가 우리 STEP4 와 정반대 채널을 지목한다**: 그들 계에서는 **옴 항이
    (전자·이온·전해질 전부) 거의 0** 이고 **cathode 고체상 농도분극이 지배**(CB-wet −0.20→−0.40 V vs
    SWCNT-dry −0.05→−0.10 V, 디지타이즈).  우리 STEP4 2C 실측은 **전자 옴 0.01–0.03 mV vs 이온
    84–90 mV** = 이온-옴 지배.  ⇒ **σ_e 3.5배 개선이 IR 을 깎아서 이기는 게 아니라 반응 균질화로 이긴다**
    — 우리 σ_e 이득을 셀 성능으로 환산하려면 **반드시 STEP4 를 거쳐야 한다**는 문헌발 경고
    (Luan 2025 "전자망은 싸고 이온이 병목" 과 같은 방향, 다른 계).
  - **PNM 절대값**(Fig S22, 그림 인쇄값): 등가 기공반경 **0.4182 / 0.4687 µm** · **기공 배위수 5.42 /
    5.89** · connectivity STD 0.1930 / 0.2482 · closed pore ≈6.05 / 3.3 %.  ⇒ 우리 A13 pore-PNM 의
    **규약·자릿수 대조 상대**(⚠ 액체 LIB · 토모 voxel 31–37 nm — 값 앵커 아님).

- **★★ 2026-09-03 — [Cronk26] τ 가 발산한다 — 우리 멱법칙은 못 한다** (`papers/cronk2026_lis_positive_electrode_geometry_fem.md` §3.5)
  - **Source Data 정확값**(디지타이즈 아님, LPSCl 상 τ, TauFactor 전 방향 평균, 3 침대 평균):
    | AM (wt%) | Sub-micron | Micron | Bulk |
    |---|---|---|---|
    | 30 | 3.3644 | **1.9800** | 2.9068 |
    | 40 | 4.3554 | 2.2159 | 3.1836 |
    | 50 | 5.9602 | 2.5742 | 3.9584 |
    | 60 | **15.3269** | 3.0857 | 5.0823 |
  - **판정 ①: 곡선은 어디서도 교차하지 않는다.**  30–60 wt% 전 구간에서 **micron < bulk < sub-micron**.
    비단조는 *곡선 교차*가 아니라 **입경에 대한 τ 의 비단조(중간 크기 최소)** 다.
    원문의 *"all cases obtaining similar results until higher AM"* 는 느슨하다 — 30 wt% 에서 이미 **1.70배**.
  - **판정 ②: 급변은 sub-micron 하나뿐**, 50→60 wt% 에서 **×2.57**(micron ×1.20 · bulk ×1.28).
    `derived(ours)` ρ_S 2.0 · ρ_SE 1.6(Table S6) + **ρ_C ≈ 2.0 가정**으로 wt→vol 변환하면 LPSCl 이
    **47.0 → 28.1 vol%** 로 떨어진다 ⇒ **LPSCl 상 percolation 문턱 접근**.
  - ★★ **우리에게 중요한 이유**: **솔브된 τ 는 문턱에서 발산할 수 있는데, 우리 σ 폼의 멱함수는 못 한다.**
    σ_ionic 의 `(φ_eff)^½`(φc_P 0.200 / φc_S 0.195 FROZEN)은 SAT-blend 로 문턱을 *부드럽게* 넣었고,
    σ_e Stage 22.5 의 `φ_AM⁴` 는 **문턱항이 아예 없어 φ_AM < 0.3 외삽 금지**(CLAUDE.md G4 가드).
    Cronk 의 τ 발산은 그 금지선의 **τ-쪽 대응 관측**이다 — 같은 물리를 다른 지표에서 본 것.
    ⇒ **문턱 근방을 다루려면 fitted 멱법칙이 아니라 solved transport 가 필요**하다는 외부 근거.
  - ⚠ **τ 절대값 전이 금지** 4중 조건: (a) **voxel 크기 미기록** (b) **RVE 대표성 미검증**(§A)
    (c) **오차막대 0건** (d) 조성 축이 **wt/vol 혼합**이고 ρ_C 미기재 ⇒ 독립 재현 불가.
    **순서(micron 최저)만 정성으로** 인용한다.
  - ★★ **"micron 최저"가 물리인지 해상도인지 분리되지 않는다**: 고정 부피분율에서 구형 장애물의 τ 는
    **스케일 불변**이다(기하에 고유 길이가 없다).  세 케이스에서 그것을 깨는 요인은 ① RVE/입경 비(400배 입자수)
    ② voxel/입경 비(미기록) ③ **PSD 폭**(Bulk 2× · **Micron 10×** · Nano 2×) 셋뿐이고, ③만 진짜 물리다
    (광대역 PSD → 충전 개선 = 우리 Furnas/bimodal 축).  ①②가 통제되지 않아 **판정 불가**.
  - **★ active surface area = 격자 의존 · 비수렴 지표** (우리 CL-25 함정의 문헌판):
    정의 `f = #(S∩LPSCl voxel)/#(S voxel)` 는 디지털 구의 껍질분율 `≈ 3h/R` 이므로 **f ∝ h → h→0 에서 0**.
    보고값 **87.6 %**(sub-micron, 30 wt%)는 **R/h ≲ 3.4** 를 함의한다(모든 껍질이 LPSCl 을 본다는 상한 가정).
    `derived(ours)` 반경 균등 PSD 의 Sauter형 R₃₂ = 40.18 / 3.753 / 0.4018 µm ⇒ **참 비표면적 3/R₃₂ 비가
    1 : 10.7 : 100** 인데 보고값 비는 **1 : 3.36 : 14.1** — **참 대비를 ~7.1배 압축**한다.
    ⇒ **순서는 진짜, 세기는 격자의 산물.**  TauFactor 는 **SA [µm⁻¹]** 를 출력하는데 τ 에만 쓰고 표면적은
    자체 voxel 비로 쟀다 = 놓친 자리.  **우리 STEP3 후처리 규약: 표면적은 차원량(µm⁻¹)으로 낸다.**
  - **★ σ 실험 앵커(조건 포함, Ti\|composite\|Ti 전차단, 75 MPa, 25 °C, 30 mV, 7 MHz–100 mHz)**:
    LPSCl 촉매전해질 **2 mS cm⁻¹** vs LPS **0.04** · LPSCl 단독 **과밀링 1.3×10⁻³ → 4×10⁻⁵ S cm⁻¹**
    (500 rpm, 1 h→10 h; Li₂S·LPS 절연상 생성) · **S+LPSCl 복합 6×10⁻⁶ → 2×10⁻⁵ S cm⁻¹**(1 h 후)
    = 촉매전해질의 **1/100** (⚠ S:LPSCl 비 미기록).
    ⇒ **밀링 1 h 창**: 계면반응은 완료하되 SE 를 안 죽이는 구간.  우리 첨가제/공정 축의 외부 앵커.
  - ⚠ **이 논문은 σ_ion·σ_e·k 를 미세구조에서 계산하지 않는다** — τ 에서 멈춘다.  **σ 삼중항은 여전히 우리 칸.**

- ★★ **2026-09-04 추가 — [Matthews24] PTFE 형태론이 우리 CL-49(PTFE 차단) 를 *함량 밴드 안에서* 지지한다.**
  (`papers/matthews2024_ptfe_nanofibril_network.md`; ⚠ **액체계 LIB — 이온상 반전, 값 전이 금지 · 형태만**)
  - **관측(stated)**: 건식 **NMC622 + 1 wt% PTFE** 는 바인더가 **선(線)** 이다 — Fig 2A/2B EDX 에서 F+C 신호가
    **가는 선**으로만 나오고, Fig 3A 는 **"활물질 표면 가림 최소(minimal obscuration) · 기공 막힘 없음
    (no pore blockage)"** 이다.  **면(面)으로 덮는 것은 슬러리 PVDF**(Fig 3C/3D = moss-like CBD).
  - **성능 짝(3전극 EIS, Table 1)**: **R_ion 50(4) Ω (건식) vs 114(28) Ω (슬러리) = −56 %**,
    R_CT 18(1) vs 20.9(9), R_cont **36(1) vs 24.6(7)**(건식이 **큼** — 저자 설명: **자립막이라 집전체 위에
    형성되지 않았기 때문**).
  - **우리 축으로**: CL-49 arm 0 은 PTFE 를 **절연체로 스탬프**하면 σ_e(SBE) 73.0 → **54.6 mS/cm (−25 %)**,
    비 1.1263 → **1.3092** 였고, 그때 "문헌의 3,000배 붕괴는 **표면 코팅** 효과라 복셀이 못 본다"고 적었다.
    ⇒ **이 논문이 그 서술을 형태론으로 뒷받침한다**: **1 wt% 대역의 건식 PTFE 는 코팅을 만들지 않는다.**
    ⇒ **부피 점유형 차단(−25 %)이 그 대역에서 옳은 그림일 가능성이 커진다.**
  - ★ **그래서 밴드로 라벨한다** — **1 wt% = 선형·저차단(Matthews 형태 지지) / 5 wt% = 코팅형 차단 가능**
    (Lee 2025 의 σ_e 3,000배 붕괴는 **PTFE 0.5 → 5 wt%** 구간이다).  ⚠ **Matthews 는 함량 스윕이 없어
    (1 wt% 한 점) 그 전이를 봉하지 못한다** — 밴드의 위 끝은 `lee2025_corolling_dryprocess_lpscl_ptfe` 몫.
  - ⚠⚠ **R_ion 을 우리 σ_ion 으로 옮기면 부호가 뒤집힌다** — 여기선 **공극(액체)이 이온을 나르므로**
    "기공 안 막음 → R_ion↓" 인데, 우리 황화물 침대에서 이온을 나르는 것은 **SE 고체**다.
    **저항 절대값·방향 모두 전이 금지.**  ⚠ **Ω·cm² 환산도 불가** (EIS 는 El-Cell PAT 인데 전극면적 미기재).

- ★ **2026-09-23 추가 — [Wang25MIEC] Li–S 복합양극의 σ_e / σ_Li 실측 + "삼상 접점" 이라는 우리에게 없는 지표**
  (`papers/wang2025_miec_tis2_lps_three_phase_interface_lis_assb.md` §3h · §7g; ⚠ **Li–S 전환형 · 유리 SE(75Li₂S·25P₂S₅ ± TiS₂) · 탄소 KB 10 wt%** — 값 이식 금지)
  - **측정(stated, `Table S11`)**: S/KB/SE = 50/10/40 복합체, 294 MPa 압착 · 55 MPa 측정, DC 분극 (전자 SS‖복합체‖SS · 이온 Li‖LPSC‖복합체‖LPSC‖Li, ±50 mV)
    순서 S-C-LPS / S-C-MIEC10 / S-C-MIEC20 / S-C-MIEC30 (mS cm⁻¹) — **25 °C**: σ_e **40.8 / 49.3 / 54.1 / 97.9** · σ_Li **0.0026 / 0.0028 / 0.0042 / 0.0048**;
    **60 °C**: σ_e 42.4 / 57.6 / 58.1 / 99.1 · σ_Li 0.0217 / 0.0224 / 0.0243 / 0.0271.
  - **방향 교차검증(frame[4], 값 아님)**: 복합체 안 **σ_e/σ_Li ≈ 10⁴** — 탄소 10 wt% 로 전자망은 넉넉하고 **이온 경로가 병목**이다.
    "전자망은 싸고 이온이 병목" 이라는 우리 σ 삼중항 서술(위 Luan 2025 줄)과 같은 방향, **다른 계**.
    SE 를 MIEC 로 바꿔도 복합체 σ_Li 는 25 °C 에서 1.6×(0.0026 → 0.0042)밖에 안 오른다 — 이득은 σ 보다 **반응 자리(계면) 쪽**이라는 논문 주장과 맞다.
  - **우리에게 없는 지표**: 논문은 이용률을 정하는 것이 AM–SE 접촉 **면적**이 아니라 **AM–SE–C 삼중 접점**이라고 본다(`Fig. 1`, dead S 는 SE 와 닿았는데 전자가 없는 황 — `Fig. 2c–e` Raman).
    우리 접촉망은 AM–SE(이온) · AM–C(전자) 접촉을 **따로** 세고 **삼중 접점 밀도는 안 센다** — 전환형 양극이나 MIEC 코팅을 볼 일이 생기면 접촉망에서 바로 셀 수 있는 양이다(**제안만**, 계획 아님).
  - ⚠ `our_dem_baseline.md` 가 아직 자리표시(값 0)라 **우리 쪽 숫자를 이 줄에 두지 않는다.** DFT 쪽 방법 감사는 `comparison_vs_ours.md` §J-45.

- ★★ **2026-09-25 추가 — [Endo01VGCF] VGCF 상 σ 의 원문 앵커: 단섬유 1 × 10⁻⁴ Ω cm (stated) · 압착분말 ≈ 0.012 Ω cm @ 0.8 g/cm³ (그림 판독) — "VGCF 83 S/cm 사고" 에 빠져 있던 조건이 여기 있다**
  (`papers/endo2001_vgcf_basic_properties_battery_applications.md` §0 · §3-1 · §3-2 · §3-6; ⚠ **순수 VGCF 압분체 · 황화물 0 · 총설(Carbon 2001) · "VGCF-H" 이름 없음**)
  - **stated (p. 1289, 4단자, 섬유 축 방향)**: 탄화(1200 °C) **1 × 10⁻³** · 흑연화(2800 °C) **1 × 10⁻⁴ Ω cm** (공칭 직경 0.2 µm).  리포가 08-18 부터 써 온 "단섬유 1e-4" 가 원문으로 확인됐다.
  - **figure-read (p. 1292)**: Fig. 7 부피밀도 **0.8 g/cm³ 고정** → HTT ≈1200 / 2000 / 2800 °C = **0.0296 / 0.0153 / 0.0119 Ω cm**; Fig. 8(흑연화) 0.8 g/cm³ 보간 **0.0125**.
    ⇒ **"0.012" 는 본문 수치가 아니라 이 점이다.**  압력값 없음 · 부피저항률은 가압 방향에 **수직**으로 측정.  원고에는 *"≈ 0.012 Ω cm (≈ 80 S cm⁻¹) at 0.8 g cm⁻³"* 까지만.
  - **분말값은 한 숫자가 아니다**: Fig. 8 에서 0.13 → 2.0 g/cm³ 사이 σ ≈ 1 → ≈ 300 S cm⁻¹ (≈ 300 배).  우리 **σ_VGCF = 100** 은 이 곡선의 **≈ 0.92 g/cm³** 자리이고
    0.8 g/cm³ 값(≈ 80–84)의 1.19–1.25 배 · 흑연화 단섬유의 1/100.  ⛔ **유도 근거가 아니다** (`R20-04`: 100 은 83 감사보다 먼저 들어왔다) — *"coincides with"* 까지.
  - **CL-81 (복셀 = `CONTACT_FREE`) 에 주는 것**: 같은 섬유가 압분체가 되면 **≈ 120 배** 저항해진다(0.8 g/cm³) — 우리가 융합으로 지운 항이 실물에서 **지배적**이다.
    🧮 DERIVED: HTT 1200 → 2800 °C 에서 단섬유 10 배 · 압분체 2.5 배 개선 — 저자 자신의 가정(*"contact resistance is the same for all samples"*)대로 풀면 흑연화 압분체 저항의 **≈ 83 % 가 HTT 무관 항**.
    ⚠ 2점 정확해라 검증 없음 · *"전부 접촉저항"* 금지 (≈ 2.0 g/cm³, 진밀도의 94 % 에서도 단섬유의 34 배 — 배향·반경방향 전도도 남는다).
  - ★ **제안 (계획 아님)**: Fig. 8 은 **같은 섬유의 σ(충전밀도) 곡선**이다 → STEP3 로 순수 섬유 RVE × 밀도 스윕 × σ_fiber 1e4 를 풀면 "융합(접촉 0) 상한 / 실측" = **밀도별 접촉 손실 인자**.
    `R20-04` ⓓ(RVE 로 국소 closure 보정)의 **조성이 안 맞는 첫 표적**.  ⚠ d/h ≈ 1.3 (0.2 µm 섬유 · 0.15 µm 복셀) · 면내 측정 · 38 vol% 압분체 생성 경로 미검토.
  - ⚠ **옮기지 말 것**: 압분체 = 섬유 ≈ 38 vol% (0.8/2.1) vs 우리 전극 VGCF ≈ 1.9 vol% (80:18:1:1) ~ 5.6 vol% (Lee 80:17:3:0.5) — **7–20 배 희박 · 기지가 SE/AM**.
    열전도 **n/a**.  "VGCF-H" 값으로 이 논문을 인용하지 말 것 (직경 0.2 vs 0.15 µm · 등급명 없음).

> 2026-10-13 추가 — `lee2026_unveiling_ptfe_dry_electrode_digital_twin` — 실구조 (FIB-SEM 20.83 nm) 복셀 FV ÷ EIS = σ_ion 1.46 · 1.42 (σ_LPSCl 입력 1.0 mS/cm, 출처 미기재) · σ_e 0.99 · 0.97 — 우리 STEP3 (CONTACT_FREE, CL-81) 와 같은 범주.  같은 구조에 σ₀ 3.0 이면 4.3–4.4 배 = σ₀ 선택이 격차를 지배.  같은 LPSCl 부피 (23.5 ↔ 23.6 vol%) 에서 배치만으로 σ_ion +57 % · σ_e +101 % (시뮬). (카드 §3-5 · §3-6 · §8-4)
> 2026-10-13 추가 — `zhang2026_polymer_electrolyte_modeling_perspective` — 외부 권고 절차의 RRN 갈래 = 우리 접촉망 (위치 표시 · 근거 아님).  이온겔 모델 24 편 중 메조 · 완전결합 0.
> 2026-10-13 추가 — `nakamura2020_dry_coating_ncm_li3ps4_core_shell` — 같은 순 SE (86.9 : 13.1 wt%) 에서 껍질 코팅 대 막자 혼합: DC σ_ion +58 % · σ_e −94 % (무탄소).
> 2026-10-13 추가 — `kim2024_optimal_cathode_composite_mechanical_mixing_se_coverage` — 총 SE 23 wt% 고정에서 σ_ion MM10 6.53 > HM23 5.81 > MM23 2.69 ×10⁻⁵ S/cm — 입히는 SE 몫에 최적점 (전부 입히면 나빠짐).
> 2026-10-13 추가 — `kawaguchi2023_doe_electrode_fabrication_dry_coated_ncm_lps` — 무탄소 코팅 Xs 0.3 은 1.8–11.0 mAh/g (NCM–NCM 전자 접촉 소실) · Rs (> 100 kHz) 는 분리막을 포함 → 복합 σ_ion 대리로 쓰지 않는다.
> 2026-10-13 추가 — `lee2024_shear_force_dry_process_cathode_coverage` — 같은 조성 세 공정의 2D 단면 SE 피복 30.6 (무바인더 펠릿) · 33.3 (습식) · 67.2 % (PTFE 건식) · 복합 σ_ion 미측정.
> 2026-10-13 추가 — `hippauf2019_dry_film_ptfe_sulfide_cathode_sheet` — PTFE ≥ 0.7 wt% 에서 양극 계면 R 41 → 61 Ω · SE 펠릿 σ 3.1 → 2.7 mS/cm (≤ 0.3 wt% 는 무바인더와 같은 율속).
> 2026-10-13 추가 — `frankenberg2025_milling_dry_processed_sulfide_cathode_microstructure` — σ_ion 최대 600 rpm/10 min · 과밀링 (≈4,700 J/g) 에서 결정자 < 25 nm · 용량 ≈90 mAh/g.
> 2026-12-21 추가 — `nadernia2026_dry_mechanochemical_linbo3_coating_hebm_ncm811_lpscl_cathode` — 사이클 전 EIS (25 MPa · 0.1 Hz–8 MHz) 에서 HEBM 이 입계 R2 44.1 → 12.5 Ω · SE/CAM 호 소멸 (셀 단위 Ω · 형상 계수 없음 → σ 로 못 옮김) · ⚠ 표 S-1 을 Brug 식으로 다시 계산하면 LNO 1.5 wt% 셀의 R4 (306 Ω) 는 f ≈466 Hz (표 4.7 Hz) 로 원문 기준 SE/CAM 띠 · Ref · HEBM 의 R4 f_char (0.028 · 0.055 Hz) 는 측정 하한 0.1 Hz 밖 — 문헌 R_int 를 쓸 때 'f_char 가 측정 창 안인가' 칸을 둔다 (카드 §4-6).

> 2026-10-13 추가 — `gandla2026_layered_cathode_degradation_diagnostics_review` — 총설 (2차 인용) 판정: 균열의 주 결과 = 넓은 이온 접촉 → 좁고 끊긴 '수송 목' · 용량은 퍼콜레이션 접촉 손실을 따른다 (정량 없음) — 우리 ps45 Hertz 망은 압축 직후에도 수송 tortuosity 의 73–75 % 가 SE–SE 접촉 협착 (같은 항).
> 2026-10-13 추가 — `kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation` — 액체 LIB 건식 NCA 양극 기공 쪽 수송 tortuosity (논문 τ = ε·κ/κ_eff = tau2) 2.91 → 2.37 · N_M 9.54 → 7.11 (인쇄 7.018 = 자리 바뀜 의심) · 표 S2 R_ion "Ω·cm²" 는 식과 안 맞고 Ω 로 읽어야 재현 · N_M 개선의 ≈45 % 는 ε 0.305 → 0.333 만으로 (Bruggeman) — SE 상 아님 → 우리 tau2 와 수치 비교 금지.
> 2026-10-13 추가 — `pan2026_thesis_rate_capable_energy_dense_cathode_composites` — 액체 LIB LMR FIB 단면 탄소 접촉 분율 η: CB 11.5–13.4 % · SWCNT+그래핀 19.9–25.7 % · 6.3–9.5 접촉/입자 · 154–313 nm/점 (STEP3 브리지 0.24 µm 와 같은 자릿수) · Holm 산술 1.9× ↔ EIS R2 ≈20–27× (R2 = 전하 전달 — Holm 검증에 쓰지 않는다).
> 2026-10-13 추가 — `lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode` — 집전체 계면 저항 (그림 2f, 측정법 · 압력 미기재) 맨 Cu 0.0084 · SBR 프라이머 0.046 · Li/Cu 0.021 Ω cm² [판독] — `nam2026_primer_layer_dry_electrode_collector` (도전성 프라이머 32 → 16–20 mΩ cm²) 와 방향 반대 · 우리 R_int 앵커 (집전체 접촉 3.5–18.5 Ω cm²) 보다 2–3 자릿수 작다 = 같은 이름 다른 양.
> 2026-11-16 추가 — `han2024_fec_mitigates_ptfe_decomposition_dry_thick_graphite_anode` [Han24] (S. Han … T. Song · W.-J. Kwak · J. Choi, J. Energy Storage 96 (2024) 112693 · 액체 LIB 건식 흑연 음극 · 실험 · 값 전이 금지) — 반쪽 셀 EIS (1 사이클 뒤 · 등가 회로 R_s – (R_SEI ‖ CPE) – ((R_ct – W) ‖ CPE)) 합 235.5 (VC 만) · 154.6 Ω (+ FEC 10 wt%) 에서 Li ‖ Li 대칭 셀 반원의 반 (76.6 · 60.9 Ω) 을 빼 전극 몫 158.9 · 93.7 Ω 를 낸다 (면적 정규화 없음) — 반쪽 셀의 상대 전극 몫을 따로 재서 빼는 꼴의 선례 · 그 Li 계면이 두 셀에서 같다는 가정은 검사 안 함 [카드 추론] · 우리 R_int (Ω cm²) 와 단위 · 계가 달라 값은 옮기지 않는다.
> 2026-11-22 추가 — `lee2025_pvp_ptfe_binary_binder_dry_thick_graphite_anode` [LeeJ25] (J. Lee … J.W. Lee · W.-H. Ryu · J. Choi, Chem. Eng. J. 503 (2025) 158271 · 액체 LIB 건식 흑연 음극 · [Han24] 와 같은 랩 · 같은 96 : 1 : 3 · 실험 · 값 전이 금지) — 10 사이클 뒤 반쪽 셀 등가 회로 (같은 꼴 R_s – (R_SEI ‖ CPE) – ((R_ct – W) ‖ CPE)) 합 25.9 ↔ 15.5 Ω (PVP 없음 ↔ 0.5 wt% · R_ct 18.2 ↔ 9.0 · 면적 정규화 없음 · 표 S2) · 대칭 셀 'R_ion' 63.6 ↔ 34.9 Ω (그림 S9 글자) 를 원문은 '전하 이동' 의 증거로 읽는다 — 대칭 셀 구성 · 추출식 · 면적 · 두께 미기재라 tortuosity · tau2 로 바꿀 수 없다 · [Han24] 의 대칭 셀은 Li ‖ Li (상대 전극 몫 빼기) · 여기는 'symmetric DG and DG-P cells' = 같은 '대칭 셀' 이 논문마다 다른 양 [카드 추론].
> 2026-11-22 추가 — `kwon2024_low_resistance_dry_ptfe_lfp_thick_electrode` [Kwon24] (K. Kwon … P.J. Kim · T. Song · J. Choi, Small Sci. 4 (2024) 2300302 · 액체 LIB 건식 LFP 양극 · [Han24] · [LeeJ25] 와 같은 랩 · 실험 · 값 전이 금지) — 같은 97 : 1 : 2 · 5.5 mAh/cm² 에서 대칭 파우치 셀 R_ion 35.01 (습식 PVDF · 2.1 g/cc · 190 µm) ↔ 6.19 Ω (건식 PTFE · 2.3 g/cc · 175 µm) [인쇄 그림 5a] · 그림 5c 막대 N_M ≈22.3 ↔ ≈4.34 · τ ≈8.80 ↔ ≈1.66 [판독] 은 τ = ε·N_M (Hg ε 0.395 · 0.382) 을 판독 정밀도 안에서 만족 = 원문 τ = 우리 tau2 (식 미인쇄 · 참고 [35] [36]) · N_M 비 5.14 ↔ R_ion × 두께 비 5.16–5.21 [카드 산술] — **같은 조성에서 바인더 형태 · 분포만으로 기공 쪽 tau2 ×5.3** · 액체가 찬 기공 상이라 SE 상 tau2 (ps45 Hertz 7.24–5.03) 와 수치 비교 금지 · 대칭 셀 전해질 · 면적 · 추출 모형 미기재 · 같은 랩 `kim2026_pregranulation_*` (tau2 2.91 → 2.37) 와 같은 꼴 · [LeeJ25] 의 'R_ion' 과는 셀 구성이 다를 수 있다 [카드 추론].
> 2026-10-13 추가 — `kissel2026_mechanofusion_derived_cathode_composite_microstructures_scalable` — CB–LIC 매트릭스 σ_e 943.7 → 같은 CB 를 껍질에 둔 복합체 1.83 mS/cm (×1/514) · σ_ion ×1/5.7 · 무탄소 전부-코팅 80:20:0 σ_e 0.034 mS/cm (우리 ps45 Hertz 인자 끔 0.375–0.467 의 1/11–1/14) — 껍질 망은 접촉 지배 · STEP3 (CONTACT_FREE) 밖.
> 2026-10-27 추가 — `zhou2026_gyroid_structural_electrolyte_stiffness_ionic_tradeoff` — 설계 자이로이드 (고분자 골격 + 액체 · 연속체 FEM 주기 균질화 · 실험 없음): 공극 0.2 → 0.9 에 κ̄ 0.0872 → 0.574 · Ē 0.599 → 0.0328 · 공극 60 % 에서 축 늘림만으로 κ̄ 0.105–0.559 (방향차 ≤ 4.0) · Ē 0.0125–0.348 (≤ 20.5) — 한 방향 안에서는 Ē · κ̄ 가 같이 움직인다 (18 점 R² 0.991 직선 [카드 산술]).  ★ 우리 STEP3 부류 (조화평균 면) 복셀 FV 로 다시 풀면 시트형 고체에서 표 I ±1.1 % (N 64 · 128 · 1 차 Richardson) · 해상도 오차 ≈ −0.28/(d_h/dx) (덜 풀린 매끈한 채널 = σ 낮음 — STEP3 σ_ion 이 vox 0.4 → 0.25 에서 +27 % 오른 것과 같은 방향 [추정]) · 이 기하엔 접촉 목이 없어 가짜 상호연결 (σ↑) 인공물은 재지 않았다.
> 2026-10-27 추가 — `wolf2026_extruder_vs_batch_mixing_core_shell_dry_sulfide_cathode` — 같은 조성 · 같은 공극 (16.1 / 16.3 %) · φ_SE 25.8 vol% 에서 압출 혼합 ↔ 배치 MF: σ_ion 0.022 ↔ 0.0072 mS/cm (×3.05 판독) · σ_e 0.357 ↔ 1.72 (×1/4.8, C65 2 wt% 있음) — 혼합 공정이 이온 · 전자 경로를 반대로 움직인다 (공정 교락 · 껍질 효과 단독 아님).
> 2026-10-30 추가 — `calpa2019_small_li7p3s11_liquid_phase_composite_cathode` — Li₇P₃S₁₁ (LPSCl 아님) 액상법 ≈500 nm vs 볼밀 >10 µm (SEM 인상 · PSD 없음): 펠릿 σ 1.0 vs 1.9 mS/cm 인데 LiNbO₃-NCM111 79 wt% 복합양극 첫 방전 154 vs 46 mAh/g (×3.35) · 30 사이클 유지 81 vs 87 % · R2 67 vs 25 Ω — 복합체 σ_eff · 기공 · τ 미측정 · 크기와 합성 경로 (국소구조 · Li₂S) 가 함께 바뀐다.
> 2026-10-30 추가 — `tron2023_rational_cathode_composite_optimization_lpscl` — 펠릿 σ ≈2 mS/cm 로 같은 두 LPSCl (lp 수십 µm · sp 수 µm 이하 · 입도 수치 없음 · 공급사 다름): 67 wt% (SE 55 vol%) 첫 방전 ≈136 vs ≈160 mAh/g (≈1.18 배 · 판독) · sp 의 AM:SE 사다리에서 85 wt% (= 70:30 vol) −36 % · 90 wt% 붕괴 — 복합체 σ_ion · 기공 미측정 (σ_e 만 DC) · 첫 사이클 · 셀 1 개씩.
> 2026-10-30 추가 — `kawaguchi2026_se_size_soc_dependent_cathode_resistance` — LPSCl D50 ≈6 µm vs <1 µm · NCM523:SE:VGCF 75:22:3 반쪽셀 · GITT 1 % SOC 계단 저항 분해 (R1 접촉 · R2 전하이동 · R3 확산): SOC > 20 % 는 큰 SE · < 20 % 는 작은 SE 가 저항이 낮고 충전 율속 = 큰 SE · 방전 율속 = 작은 SE — 정적 σ_ion (SOC 없음) 과 견줄 때 SOC 를 적어야 성립 · 두 입도 · 한 조성 · 순수 SE σ 미기재.
> 2026-10-30 추가 — `lin2025_submicron_lpscl_cathode_li_kinetics` — 습식 볼밀 LPSCl (D50 11.88 → 2.34 µm · 재열처리 없음 → 펠릿 σ 4.96 → 1.51 mS/cm) 을 NCM811 70 wt% 복합양극에: 기공 21.12 → 18.68 % (450 MPa) · 'ion tortuosity' 3.91 → 1.77 · 첫 방전 175.7 → 197.5 mAh/g · 0.5C 200 사이클 84.7 → 93.4 % — τ 는 σ_eff · ε_SE · 어느 σ_SE 인지 미보고라 재계산 불가 · 입도 ↔ 밀링 손상 교란 (D50 기준 우리 D2–D3 대역 · D0.7 아님).
> 2026-10-30 추가 — `lei2026_se_particle_size_effects_review` — 리뷰 (새 자료 0 · 수치 전부 2 차 인용 · 그림 출처 · 수치 결함 여럿): SE 입도 절충 지도 — 작은 SE = 접촉 · 충진 · 퍼콜레이션 ↑ / 응집 · 입계 · 부반응 ↑, 큰 SE = 이온전도 ↑ / 치밀화 · 퍼콜레이션 ↓ · 복합양극 τ 핵심 변수 λ = D_CAM/D_SE · SE 분율 · PSD · 피복 (`Table 3`) — 수치는 원 논문 카드를 거쳐서만 인용.
> 2026-11-06 추가 — `schmitt2026_chemomech_stability_dry_cathode_separator_sheets` — ① LPSCl 분리막 σ_ion vs PTFE 0 · 0.5 · 1 wt% = 2.35 · 2.04 · 1.82 mS/cm (EIS · 200 MPa · 0.2 · 0.75 wt% 판독) = 부피 배제 (Maxwell · 0.43 · 0.86 vol% [카드 산술]) 예측 하락의 ≈18–20 배 → Rint ② S1 face_alpha 의 사전 점검 후보 (현 세대 STEP3 centerline 은 같은 함량 쌍 SBE ↔ DBE 이온 차 0.9 % · 분리막은 12 %) · ⚠ 0 wt% = 공정 안 거친 분말 (교락) ② NCM85 : LPSCl 70 : 30 wt% 건식 양극 시트 (PTFE 0.5) σ_ion 2.8 · 4.5 · 5.3 × 10⁻² · σ_e 7.6 · 5.3 × 10⁻⁴ · 1.0 × 10⁻¹ mS/cm (uncoated · LiNbO₃ · + C65 1 wt% · DC · 200 MPa) — 같은 CAM 70 wt% 의 이온 앵커 Bazzoun 0.137 의 1/2.6–1/4.9 · f 0.014–0.026 (우리 f_SBE 0.184) · SE 층 차감 여부 [미확인] · C65 1 wt% = SE + C 기지 3.3 wt% (Reisacher p_c ≈4 wt% 아래 = 퍼콜레이션 전 전자망).
> 2026-11-06 추가 — `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` — GeoDict 0.2 µm 복셀 (접점 = 복셀 융합 · 협착 항 없음 = 우리 STEP3 와 같은 CONTACT_FREE 부류 · CL-81) 위 SE 상대 유효 확산 f = 0.060 (CUP) → 0.128 (WIP) = 이온 σ 비 ×2.13 과 같다 · σ_ion,eff / f = 0.125 mS/cm 로 두 침대 같음 = 이온 계산의 SE 고유 σ 함축 (입력값 원문 없음 · 축 단위 확인 필요) · tau2 (φ/f · φ = Fig. 6 판독) ≈4.3–4.7 → 2.4–2.5 [카드 산술] — 우리 ps45 Hertz FULL 5.03–7.24 · 협착 뺀 CF 1.25–1.79 사이 (조성 · CBD · 기공 다름 · 크기 비교 금지) · AM–SE 비계면적 +22 % (0.049 → 0.060 m²/g · 분모 · 넓이 추정기 미확인 — 값보다 비만).
> 2026-11-12 추가 — `kodama2020_high_pressure_insitu_xct_sulfide_se_voxel_simulation` — 순수 황화물의 **누른 채 CT 를 그대로 격자로 쓴 복셀 유한체적 σ** (기공 0 · SE = 400 MPa 펠릿 σ (값 미인쇄) · 접촉 저항 0 · 350³ · 1.62 µm = 우리 STEP3 와 같은 CONTACT_FREE 부류 · CL-81) ÷ 같은 시료 EIS = Li₆PS₅Br **1.80 (8.7 MPa) → 1.20–1.27 (32) → 1.15 (63) → 1.07 (104)** · Li₆PS₅Cl **2.3–2.6 (9.4) → 1.03 (96)** · LPS 유리 · 유리세라믹 0.70–1.28 (양쪽으로) [판독 · 카드 산술] — 계산 > 실측 방향은 CL-81 '상한' 과 같고 크기는 밀도에 강하게 달린다 (저밀도 ×2 안팎 · 고밀도 ×1.05 안팎).  저자 결론 *"contact resistance … negligibly small"* 은 고압 (≥ 60–100 MPa) 일치 + 출처 없는 0.2 % 내력 (≈40 MPa = 20 GPa × 0.002) 에 기댄다 · `otani2023_…` (ref 22) 과 서로를 근거로 든다 (이 논문 refs 19 · 20 = Otani 그룹).  ⛔ 우리 복합체 · 우리 해상도 (SE 지름당 2.5–7 복셀 ↔ 그들 입자 지름당 46–93) 로 배수를 옮기지 않는다 · 입력 σ 를 치밀 펠릿 값으로 두는 관례는 우리 σ_grain 3.0 (CL-91) 과 같은 꼴.
> 2026-11-12 추가 — `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` — 순수 LPSCl 의 **σ 는 입계 (GB) 가 정하고 벌크는 압력에 둔하다**: 저온 EIS + DRT · CNLS (≈10⁻¹⁰ F 벌크 · ≈10⁻⁹ F GB) — Ea 벌크 0.44 → 0.40 · GB 0.42 → 0.33 eV (127 → 510 MPa · Table 1 · Fig 6a 판독 재현 ≤ 0.006 eV) · R_GB/R_bulk 2.7–3.4 (510 MPa · −36 ~ −18 °C) [카드 산술] · QENS 가루 = 510 MPa 펠릿 → 우리 σ₀ = 펠릿 값 (σ_grain 3.0 · CL-91) 을 압력 무관으로 두는 관례 쪽 증거 (≤ 510 MPa).  ⚠ 원문 'GB 없는 σ' 5.3 mS/cm (QENS D 2.28×10⁻¹¹ m²/s + NE) 은 재현 안 됨 — 모든 Li 면 35.5 mS/cm · 화학식 단위 밀도면 5.2–5.9 [카드 산술 · 추론] · `ou2026` 의 '31.01 mS/cm @ d ≈ 491 nm' 은 Ou 가 다시 낸 값 + Table S1 단위 오기 — σ₀ 자리에 쓰지 않는다 · 누른 채 σ(P) 0.66 → 1.62 mS/cm 는 결과 전 대조 후보 (순수 SE · NEI · RT 표지).
> 2026-11-12 추가 — `koenig2023_wet_milling_se_ion_tortuosity_composite_cathode` — 복합 양극 이온 τ_eff (= 우리 tau2) 실험 곡선 둘: HDM 6.3 · ≈21 · 35.4 ↔ LWM 3.1 · ≈4.7 · 8.0 (ε_SE ≈0.45 · 0.29–0.32 · ≈0.235 · SOC50 대칭셀 Warburg-short · 가운데 값 판독) — 단 σ₀ = 각 SE 자기 펠릿 (4.43 · 1.09 mS/cm · 25 °C 외삽) 이라 **절대 σ_eff 는 0.235 근처 ≈0.029 ↔ ≈0.032 mS/cm (+10 %) · 0.45 근처 ≈0.32 ↔ ≈0.16 (−49 %)** [카드 산술] · 본문 R_ion · 두께 · ε 로 다시 낸 τ 비 8.37 ↔ 인쇄 5.62 (σ₀ 무관 불일치) — 우리 σ_ion 교차검증 표적으로는 방향 · 자릿수만 (LPSClBr₀.₇ · 탄소 없음 · R_ion 대부분 외삽).
> 2026-11-16 추가 — `kashkooli2016_nanoxct_lfp_multiscale_rev_tortuosity` — (액체 LIB · 상용 LFP 양극 · 압밀 없음 · 값 전이 0) 나노 CT (복셀 16 nm · 분해능 50 nm) 재구성 위 **정상 열전도로 상별 τ** (식 4 D_eff = Dε/τ → 우리 tau2 자리 · Cooper 2014 [48] 방법) — 전해질 2.2472 · 고체 1.7311 (1.5 µm 정육면체 · 세 방향 조화평균 [카드 산술]) = Bruggeman 의 1.42 · 1.34 배 · 고체상은 영역 확장으로 이웃 AM 을 **융합**하고 σ 0.03 S/m 을 D_LFP 와 함께 방전 곡선에 **맞춤** (= 접촉 · 탄소망 저항을 맞춘 유효 σ 하나에 묻음 · 우리 STEP3 CONTACT_FREE (CL-81) · σ_VGCF 유효 망 상수 (CL-47) 와 같은 꼴 [카드 해석]) · 검증 = 같은 셀 방전 곡선 한 벌 (3.0 V 용량 모델 ÷ 실측 1.05–1.14 ↔ P2D 1.10 → 0.73 [판독] · 1C 는 P2D 가 더 가깝다 · 오차 지표 없음) · ⚠ 미시 Li 농도가 원문 c_max 22,800 mol/m³ 의 최대 4.65 배 · 인쇄 OCP 로 γ < 0 (y 0.13–0.72) [카드 산술] → 미시 분포의 **크기는 인용하지 않는다** · 우리 쪽 = 방법 (상별 정상 전도로 f · tau2 · 방향 평균 규칙 · REV 두 규칙) 뿐.
> 2026-11-16 추가 — `siroma2016_ac_impedance_tlm_electron_electron_connection_effective_conductivity_assb` — 황화물 유리 (75Li₂S·25P₂S₅ · 25.5 µm) + LiNbO₃ NCM523 (11.6 µm) **무탄소** 펠릿 (30 MPa 1 분 · 25 °C · 기공 미보고 · vol% = 가정 진밀도 고체 비) 에서 **이온 · 전자 유효 σ 를 한 셀로** — SUS | 시료 | SUS (원문 'electron-electron connection' = Siroma 2015 T형) 임피던스의 저주파 물방울 두 끝 HFR = R_ion·R_e/(R_ion + R_e) · LFR = R_e (식 17–18) · NCM 50 · 60 · 70 vol% σ_ion **8.90 · 3.98 · 1.58 × 10⁻⁵** · σ_e **3.18 · 9.73 · 17.8 × 10⁻⁵ S/cm** (표 S1 의 1/r [카드 산술]) · AC σ_e ÷ 같은 펠릿 DC (10 mV · 10 s) = 0.992 · 1.003 · 0.989 · SE 펠릿 σ₀ 5.5 × 10⁻⁴ → f 0.162 · 0.072 · 0.029 (φ_SE^2.6–2.95 · Bruggeman 의 1/2.2 → 1/5.7) · 정규화 = 전극 전체 단면 (우리 접촉망 σ_full 과 같은 꼴) · ⚠ σ_ion 은 모형 의존 (같은 NCM_50 스펙트럼 세 모형 22 %) · 같은 논문 그림 6 (b) 는 표 S1 보다 16.8 · 22.0 · 39.1 % 낮다 (벡터 [판독] · 50 % 점 = 모형 (b) 값) · NCM_70 은 물방울 폭이 R_e 의 8 % 뿐이라 HFR 1 Ω cm² 오차가 R_ion 7 % · 고주파 반원 = '입자 간 접촉 저항' 가설 (전자 줄 gb 몫 97 %) ↔ 이온 줄 입계 가설 — 임피던스만으로 못 가른다 (원문 p.223) — 우리 Holm 협착 (FULL ↔ CONTACT_FREE · CL-81) 과 같은 질문이지만 크기 대조 불가 · 재료 (유리 SE · NCM523 · 무탄소) · 30 MPa · 공칭 φ → **절대값 전이 0** · 쓰는 것 = 연결형 선택 규칙: 우리 탄소 첨가 복합 (DC 앵커 SBE 1.63 · DBE 4.68 mS/cm 와 Bazzoun EIS 0.137 → K = σ_ion/σ_e ≈ 0.03–0.08 [카드 산술 · 다른 시편을 섞은 어림]) 은 원문 분류로 '전자 저항이 작은 쪽' → 이온 = Z형 대칭 셀 + α(K) = (1 − K + K²)/(1 + K) 보정 (식 14 · 0.85–0.94) · 전자 = DC.
> 2026-11-16 추가 — `strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation` [Strauss18] (F. Strauss · … · T. Brezesinski, ACS Energy Lett. 3 (2018) 992–996 · 실험 · DEM 없음) — **탄소 없는 복합 양극 = 우리 DEM σ_e (AM–AM 접점망 · DEM 에 탄소 없음) 의 실험 짝**: NCM622 (코팅 없음 · 다결정 2차 입자) : β-Li₃PS₄ = 7 : 3 wt · 375 MPa 성형 → 55 MPa 측정 · SOC 0 의 DC 분극에서 AM d50 4.0 → 8.3 → 15.6 µm 로 전자 부분 σ **8.8 × 10⁻⁴ → 3.8 × 10⁻⁵ → 1.4 × 10⁻⁶ S cm⁻¹** [판독 · 본문 '≈10⁻³ → 10⁻⁶'] · 이온 ≈10⁻⁶ (크기 무관 · 맨 SE 0.2 mS cm⁻¹ 대비 f ≈0.003–0.006) · 첫 충전 뒤 비활성 (전자 고립) CAM **2 / 27 / 31 %** (ex situ XRD 두 상) · 같은 분말 액체 LIB 는 크기 차 없음.  ⇒ ① 이어진 구 망의 σ_eff 는 크기와 무관하므로 (같은 변형률 · 접촉 반지름 ∝ R) 2.8 자릿수 차는 **연결성** 에서만 온다 — 우리 DEM 이 φ_AM ≈0.48 (고체) 근처에서 그 percolation 변화를 내는지가 결과 전 대조 (단계 7 · D0 · 방향만) ② 우리 Stage 22.5 폼의 크기 항 부호 (코퍼스 적합 · `shi2019_high_am_loading_particle_size_assb` L570–571 의 정정) 를 이 실측과 견준 적이 없다 · 이 논문을 NCM(r) 입계 계수나 'AM_S = 단결정' 라벨의 근거로 쓰지 않는다 (시료 전부 PC · 기전 = 망 연결) ③ 값 전이 0 (NCM622 · β-Li₃PS₄ · SE 입경 · 기공 [미확인] · 원문 대략값 ≈90 µm · 1.9 mAh cm⁻² 끼리 안 맞음 · 인쇄 σ 식 = (R×A)/l 거꾸로).
> 2026-11-16 추가 — `nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch` — **'피복' 의 또 다른 정의 (전기화학)**: GITT 식 (1) 로 푼 접촉 면적 ÷ BET (0.64 m²/g) = **1.2355 × (ΔE_s/ΔE_t)** [카드 산술 · D 1.72 × 10⁻¹¹ cm²/s (액체 셀) · τ 60 s · V_M 20.29 cm³/mol (NCM111 값) · M 90.13 g/mol (Li 뺀 host)] — 질량이 지워지고 D^(−1/2) · V_M/M · BET 분모에 걸린다.  건식 12.9–25.2 % (NCM 85–70 wt%) 가 우리 DEM Hertz ≈16–18 % 근처인 것은 정의가 달라 우연 [카드 추론] — 수송 대조에는 같은 논문 안의 비 (슬러리/건식 0.45–0.91 · R₂ × 피복 3.9 배 흩어짐 = R₂ 를 피복 하나로 설명 못 함) 와 '부하 1.4 배에서 SE 가 적을수록 용량 하락 큼' (D85 130 → 85 mAh/g · 저자: SE 영역 이온 수송 병목) 방향만 쓴다 · LPSCl 펠릿 3.2 mS/cm @ 30 °C (370 MPa · Ea 0.32 eV → 25 °C ≈2.6 [카드 산술]) = 우리 솔버 3.0 · 보고 σ₀ 1.5 옆의 '펠릿값' 하나 더.
> 2026-11-16 추가 — `sakuda2011_pld_sulfide_se_coated_licoo2_composite_cathode` [Sakuda11] (A. Sakuda · A. Hayashi · T. Ohtomo · S. Hama · M. Tatsumisago, J. Power Sources 196 (2011) 6735–6741 · 실험 · 계산 없음) — **SE 를 막으로 두면 입자로 둘 때보다 훨씬 적은 양으로 이온 경로가 이어진다**: LiNbO₃ 선코팅 LiCoO₂ (ca. 10 µm) 에 PLD 80Li₂S·20P₂S₅ 비정질 막 (σ 7.9 × 10⁻⁵ S/cm @ 25 °C · 기판 위 막의 값 [29]) 만 입히고 SE 입자 없이 360 MPa 로 누르면 가역 용량 비코팅 0 (충방전 불가) → 15 · 35 · 65 mAh/g (10 · 40 · 120 min · 막 ≈1 wt% = 50–70 nm @ 40 min (이전 보고 [28] 의 TEM) · ≈3 wt% @ 120 min (추정)) · 200 °C 열처리 뒤 69 · 막 (20 min) + SE 입자 10 wt% = 95 mAh/g (= SE 입자 30 wt% 단순 혼합 · 복합체 질량 기준 86 vs 67) [인쇄 · 그림 8 방전 끝 판독 16.4 · 58.1 · 91.9 = 인쇄 20 · 60 · 95 보다 2–3.6 작다] · 비코팅 + SE 10 wt% 의 LiCoO₂–SE 계면 저항 ca. 850 Ω ↔ 이전 논문 셀 (SE 30 wt%) ca. 300 Ω = 2.83 배 (저자 해석 = 접촉 면적 · 다른 셀끼리) · LiNbO₃ ≈60 · SE 막 ≈30 Ω [판독].  → 우리 DEM (SE = 구) σ_ion 은 막 1–3 wt% (매끈한 구 기하 3–13 vol% of LiCoO₂ [카드 산술]) 를 '흩어진 SE 구' 로밖에 못 나타내 경로 없음 쪽으로 간다 — σ_ionic 폼 문턱 φc 0.195–0.200 (CLAUDE.md) 은 막에 적용되지 않는다 [카드 추론] · Rint ② 의 '계면 저항 ∝ 1/접촉 면적' 과 같은 방향의 정성 대조 (값은 맞춤 표적 아님 · LiCoO₂ · 80Li₂S·20P₂S₅ · 셀 하나씩).
> 2026-11-16 추가 — `hayakawa2023_dry_coated_composite_particles_conductive_additives_ab_vgcf` [Hayakawa23] (E. Hayakawa · H. Nakamura · S. Ohsaki · S. Watano, J. Power Sources 555 (2023) 232379 · 실험 · 계산 없음) — **같은 순 조성에서 비전도 SE 껍질이 전자 경로를 끊는다 · 껍질 안에 든 탄소만 AM 까지 전자를 나른다**: NCM523 (LiNbO₃ 1 wt% · 4.3 µm) 에 Li₆PS₅Cl (0.7 µm · 2.02 mS cm⁻¹) 을 Nara 건식 충격 블렌딩 (13,000 rpm · 5 min) 으로 입힌 코어–셸 (순 SE 16.9 wt%) ↔ 막자 혼합 (16.0 wt%) 의 360 MPa 압분체 EIS (이온 차단 셀 · N = 3): σ_e **1.36 × 10⁻⁶ ↔ 2.84 × 10⁻⁵ S cm⁻¹ (×1/21)** · σ_ion **3.21 ↔ 3.52 × 10⁻⁵ S cm⁻¹ (SD 안 · 유의차 없음)** [판독 · 벡터 경로 좌표] — 같은 그룹 `nakamura2020_dry_coating_ncm_li3ps4_core_shell` (Li₃PS₄ · DC σ_e −94 %) 와 같은 크기 (−95 %).  AB (≈35 nm) 는 껍질 (100–1000 nm) 안에 들어가 σ_e ×4.7 (그래도 막자 혼합의 0.22) · 율속 (2 C 방전 97.7 ↔ 63.9 mAh g⁻¹) · 50 사이클 92.9 % 를 살리고, VGCF (≈150 nm × ≈6 µm) 는 입자 밖에 남아 σ_e 를 막자 혼합의 **17.6 배 (5.0 × 10⁻⁴)** 로 올리면서도 율속 (2 C 30.7) · CV 가 가장 약하다 → 원문 *"these electrical conductivities … are not an indicator of the ease of supplying electrons to AM particles"* (p.7) = **우리 판–판 망 σ_e 와 AM 입자별 전자 접근성은 다른 관측량** (탄소를 넣어 층 σ_e 가 오를 때 특히) · 우리 ps45 Hertz σ_e 인자 끔 0.375–0.467 mS cm⁻¹ 는 이 논문 무탄소 막자 혼합 0.028 의 13–16 배 (CAM · LiNbO₃ · 측정 다름 · 오차로 읽지 않는다) · 기공 · 두께 · 압력별 측정 없음.
> 2026-11-16 추가 — `kissel2025_cathode_mixing_quality_cam_utilization_reproducibility_press_cells` [Kissel25] (M. Kissel · … · J. Janek, Adv. Energy Mater. 15 (2025) 2405405 · 실험 · 계산 없음) — **'정적 CAM 이용률' = 연결된 CAM 몫의 셀 안 실측** (OCP 이완 · Conforto 2021 [40] 각색 · 식 3): 단결정 NCM82 : Li₆PS₅Cl : CNF = 70 : 30 : 1 · 375 MPa 3 min → ≈80 MPa · 25 °C 에서 74–95 % (진동밀 87–93 % [원자료 workbook]) · 0.1 C gross 용량과 r = 0.95 (R² 0.90) · 이용률로 나눈 active 201.4 ± 3.0 mAh/g = 액체 기준 셀 · 1 차 혼합도 (= 이용률 · 정적) ↔ 2 차 혼합도 (= 수송 경로 tortuosity · 유효 전도도 · 이 논문은 재지 않음 — *"not possible in this study"* p.7).
> · 우리 접촉망 쪽 짝 [카드 추론]: 전자 활성 몫 (`electronic_active_fraction`) ∧ Li 접근 (SE 경로 또는 이웃 CAM) — 원문 범주 ii (SE 이온 접촉을 다 잃어도 연결된 CAM 으로 Li 가 들어가면 '정적 활성' · p.10) 때문에 `am_ionic_isolated_pct` 단독은 짝이 아니다 · 이용률은 계면 면적 · 피복과 비례하지 않는다 (*"there is no direct connection between the CAM utilization and the microscopic active interface area"* p.8) → 피복 축과 섞지 않는다 · 2 차 혼합도의 자리 = 우리 망 해 (σ_ion · σ_e · 수송 tortuosity).  ⛔ CNF 1 wt% · 단결정 AM 하나 (d50 3.3 µm) · 3.1–3.4 V (In/InLi) 낮은 SOC 창 — 우리 무탄소 NCM811 (P/S) 침대에 절대값 전이 금지 · 결과 전 대조 항목으로만.
> 2026-11-16 추가 — `puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups` [Puls24] (Nat. Energy 2024 · 21 그룹 · 실험만) — **σ₀ 의 실험실 간 띠**: 조정 그룹 Li₆PS₅Cl 펠릿 (380 MPa 3 분 · 60 MPa 틀 압력 아래 · R–CPE · σ = l/(R·A)) 25 °C **1.63 · 1.85 mS cm⁻¹** · Ea 0.388 · 0.400 eV [인쇄 SI 표 25 · 26] ↔ 같은 분말의 셀 분리막 겉보기 σ = l_SE/R0 (DRT 고주파 집중 저항 · 저자 *"the resistance of the separator"*) **0.89–2.81 mS cm⁻¹** (20 셀 · 10 그룹 · 중앙 1.41 · 2 번째 충전 R0 [카드 산술]) — 조립 차이만으로 ×3 · R0 는 조립 최대 압력과 음의 상관 (Spearman −0.61 · 720 MPa 셀을 빼면 −0.76 [카드 산술] · SI 그림 9A 는 200–600 MPa 축이라 그 셀이 빠진다).
> · 우리 쪽: σ₀ 보고 기준 1.5 mS/cm 는 띠 안 · 솔버 상수 3.0 (펠릿값 · CL-91) 은 띠 위 — 절대 σ_ion 을 실험과 견줄 때 σ₀ 를 한 값이 아니라 이 띠로 민감도 표지 (맞춤 표적 아님 · R0 에 분리막 밖 저항이 섞일 수 있음 · 두께 기록 미검증).
> 2026-12-01 추가 — `sakuda2017_assb_electrode_sheets_slurry_coating_sulfide` [Sakuda17] (A. Sakuda · K. Kuratani · M. Yamamoto · M. Takahashi · T. Takeuchi · H. Kobayashi, *J. Electrochem. Soc.* 164 (2017) A2474–A2478 · 실험 · 계산 없음) — **결합제 3 wt% 황화물 SE 시트의 '성형압 – 상대밀도 – σ' 짝 둘**: 75Li₂S·25P₂S₅ 유리 (Li₃PS₄) : SBS 97 : 3 (질량) 슬러리 → 코팅 · 건조 상대밀도 61 % → 330 MPa 성형 80 % · 0.1 mS cm⁻¹ / 410 MPa 성형 85 % · 0.2 mS cm⁻¹ (25 °C · 자립 시트) · 같은 SE 분말 펠릿 ≈0.4 mS cm⁻¹ (그 펠릿의 압력 · 밀도 [미확인]) [인쇄 p.2] · 측정 셀의 하중 · 전극 · 주파수 · 저항 읽는 법은 적지 않았다 [미확인].
> · 우리 쪽 [카드 추론]: 결과 전 대조 항목은 **방향** (같은 조성에서 더 세게 성형 → 더 조밀 → σ ↑) 과 짝의 꼴 (성형압 · 상대밀도 · σ 를 같이 적는다) 뿐 — 두 점은 서로 다른 성형 조건이라 연속 가압 궤적 · σ(P) 법칙 · Heckel 로 읽지 않는다 · 결합제 (SBS) 는 우리 DEM 에 없다 → 펠릿 대비 시트 비 (≈0.25 · ≈0.5 [카드 산술]) 를 결합제 효과로 읽지 않는다 (펠릿 밀도를 모르니 밀도 차와 섞인다) · σ₀ 를 견줄 때는 위 [Puls24] 띠 규칙.
> · ⛔ 넘지 말 것: 유리 Li₃PS₄ (LPSCl 아님) · 결합제 시트 · 측정압 · 두께 · 전극 미기재 · 그림 4 의 분리층은 무결합제 압분 펠릿 (시트 σ 측정법을 보충하지 않는다) · 전 셀 ≈155 Wh kg⁻¹ 은 세 층 질량 기준 (집전체 · 외장 제외) · 표지 광고의 압력 범위는 이 연구와 무관.
> 2026-11-17 추가 — `ohashi2020_stress_distribution_composite_electrode_sulfide_assb` [Ohashi20] (A. Ohashi · M. Kodama · Sun X. · S. Hori · K. Suzuki · R. Kanno · S. Hirai, J. Power Sources 470 (2020) 228437 · 실험 + 영상 기반 계산 · 압밀 계산 없음) — **기하만 넣은 복셀 σ 는 단단한 상이 많을수록 실측을 더 넘는다**: LGPS + ZrO₂ (활물질 대리 · 200 GPa) 19 · 42 · 55 · 67 vol% · 100 MPa 누른 채 CT (4 × 4 × 5 µm) 위 전도 — SE 를 σ(100 MPa) 로 고르게 둔 Case 1 (= 우리 STEP3 꼴 · CONTACT_FREE · CL-81) ÷ 같은 시료 DC = **1.72 · 1.78 · 4.71 · 4.17** [판독 Fig 7] ↔ 같은 그룹 순수 Li₆PS₅Br 의 1.07 (104 MPa · `kodama2020_…`) · 선형 탄성 복셀 FEM 응력 (MPS 또는 방향별 NS) 으로 SE 복셀마다 순수 LGPS σ(P) 를 읽어 넣으면 0.67–1.66 (막대 = E_SE 0.3 ↔ 21.7 GPa · 폭 ×1.3–11.6 — 판별력 약함 · 저자: Case 2 ↔ 3 구분 불가).
> · 읽는 법 [카드 산술 · 추론]: 42 vol% 에서 Case 1 → 2 감소 ×0.43 ↔ SE 평균 66 MPa 만 쓰면 ×0.76 — σ(P) 저압 급경사 (0.6 → 8.4 MPa ×21 [판독]) 때문에 저응력 꼬리 · 좁은 목이 복합체 σ 를 정한다.  ⛔ 배수 전이 금지 (LGPS · ZrO₂ · 복셀 4–5 µm 에서 SE 는 매질 · 실측 복합체 σ 절대값 미인쇄 — Wiener 로 순수 SE 의 ≤ 47 · 33 · 9.6 · 7.9 % [카드 산술]) · 우리 쪽 = STEP3 σ_ion 을 실험 옆에 둘 때 'AM 분율이 클수록 상한 과대가 커질 수 있다' 한정어 · 응력 → 국소 σ 는 우리 순수 LPSCl σ(P) 와 같은 침대 복합체 σ 실측이 있을 때만.

> 2026-11-17 추가 — `ohashi2021_am_youngs_modulus_ion_transport_voxel_fem_ct` [Ohashi21] (A. Ohashi · M. Kodama · N. Horikawa · S. Hirai, J. Power Sources 483 (2021) 229212 · 실험 + 선형 탄성 복셀 FEM · **이온 수송 계산 없음** — 고압 CT 해상도 부족) — **단단한 활물질 대리는 같은 압력에서 SE σ 에 벌점을 주고 포화 압력을 올린다 · 무른 대리는 반대 (실측 · 누른 채 정전위 EIS · 25 °C)**: 순수 Li₅.₅PS₄.₅Br₁.₅ σ 0.87 (100) → 1.73 (200) → 2.75 mS/cm (400 MPa) [판독 벡터] · 포화 ≈300 · 지르코니아 22 % ≈350 · 39 / 52 % > 400 · 나일론 ≈250 MPa [인쇄] · 200 MPa 에서 분율이 7–22 %p 더 큰 나일론 복합체가 지르코니아와 같거나 높다 (나일론 29 % ÷ 지르코니아 22 % = 1.22 · 61 % ÷ 39 % = 1.06) → 400 MPa 에서 0.98 (표지 흩어짐 ±2 % 안) [판독 · 카드 산술].
> · 읽는 법 [카드 산술 · 추론]: 같은 인가압 순수 SE 대비 f — 200 MPa 지르코니아 0.135–0.553 (= Bruggeman (1 − φ)^1.5 의 0.41–0.80) · 나일론 29 / 61 % 0.676 / 0.242 (0.99–1.13) → 400 MPa 0.74–0.95 · 0.70–1.08 로 가까워짐 · ≈100–130 MPa 첫 표지는 순수 SE 의 0.12–0.17 (≈50 µm 대리의 '늦은 시작').  ⛔ 같은 분율 짝 없음 · 두 대리는 모양 · 소성도 다르다 · 겉보기 tau2_app (1.1–2.9 @400 MPa) 는 SE 상태 차이가 섞여 우리 tau2 (σ₀ 고정) 와 다른 양 · 우리 쪽 = 접촉망 σ_ionic(P) 사다리 (100–600 MPa) 에서 'AM 많을수록 포화가 늦어지는가' 를 방향 항목으로 (크기 대조 금지).

> 2026-11-17 추가 — `tian2017_contact_area_loss_assb_simulation` [Tian17] (H.-K. Tian · Y. Qi, J. Electrochem. Soc. 164 (2017) E3512–E3521 · 1-D Newman 전기화학 FEM + Persson 탄성 접촉 · 입자 · 실험 없음) — **접촉 손실을 전기화학에 넣는 두 갈래 꼴**: 반응 면적 (교환 전류 i₀ ∝ γ = A/A₀) + 닿지 않은 LiCoO₂ 는 못 쓴다 (계면 원천 ∝ 1/γ · 원문 스스로 최악 가정) · Li | LiPON-like 1500 nm | LiCoO₂ 320 nm 박막 셀 · 1 C γ 0.8 → 용량 −20 % · 10 C γ < 0.85 → 80 % 아래 [인쇄 p.8] · 3.8 V 기울기 ≈1 (가정의 결과) · 4.0 V −0.34 → −0.26 [인쇄] (같은 율 · 같은 차단의 γ = 1 기준이면 상대 손실 24.8 → 36.2 % / 접촉 −25 % [카드 산술]) · *"the current density at the solid-electrolyte side of the interface is not affected by the loss of contact area"* (p.5) → **협착 (Holm · 퍼짐) 항 없음**.
> · 우리 쪽 [카드 해석]: 반응 면적 꼴 = 우리 A10 사이클 접촉 원장의 반응면 R_ct 몫과 같은 자리 · '닿지 않은 물질 → 용량' 갈래는 그 원장에 없다 · 우리 접촉망의 Holm 협착은 이 논문에 없다 → 같은 접촉 손실이라도 수송 (협착) 벌점과 반응 · 물질 벌점을 따로 적는다 · 접촉 비율은 관찰 척도와 함께 정의한다 (원문 = 1 C Li 확산 길이 √(4Dt) 3.6 µm ↔ 우리 피복 띠 0.14 µm · 26 배 [카드 산술]) · 재료 (LiCoO₂ · Li₃PO₄ · LGPS · TiS₂) · 1-D · 값 전이 0.


> 2026-11-18 보강 (SI 반입) — `schneider2023_particle_size_pressure_transport` [Schn23] — **복셀 FV (1 µm · BEST · U = 1 V) 가 '계면 저항 0' 가지라는 원문 문장 + 그 가지가 저압에서 실험보다 높게 나온 대조 한 건.**
> · 원문: *"the electrolyte material was treated as a homogeneous phase without any additional grain boundary resistances between individual particles"* (SI p.S-29 – S-30) · σ_eff = l · j / U (식 S15) · σ_eff,max 로 정규화 · bulk σ 는 ΔV 로 압력에 따라 줄임 (식 S16 · 1.4 cm³/mol · 298 K 에서 exp(−0.565 Δp[GPa]) [카드 산술]).
> · EIS 회로 = 저항 + CPE 하나 (p.S-25 · Nyquist 그림 S11 에 반원 없음) — 입계를 따로 재지 않았다 ⇒ 본문의 '작은 입자 → 입계 많음 → σ↓' 는 저자 해석 (디커플링 안 됨).
> · 우리 쪽: 우리 복셀 FV (STEP3) 와 같은 CONTACT_FREE 가지 (원장 `CL-81`) 의 외부 사례 — 정규화 σ 만이라 절대 배수는 못 준다 · 누른 채 잰 실험 σ 와 견줄 때 bulk σ 의 가역 압력 감소 (이 재료 0.3 GPa 에서 −16 %) 를 표지 · LPSCl ΔV 는 이 논문에 없다 · 이 논문을 `Cronau(r_SE)` 의 근거로 쓰지 않는다 (원장 `SELF-51`).

> 2026-11-22 추가 — `ohsaki2021_liquid_phase_shaking_li3ps4_size_control_fine_li2s` [Ohsaki21] (S. Ohsaki · T. Yano · A. Hatada · H. Nakamura · S. Watano, Powder Technol. 387 (2021) 415–420 · 합성 실험 · 계산 없음) — **SE 를 분쇄하지 않고 원료만 작게 한 서브 µm 황화물 SE 의 σ (같은 측정 안의 짝)**: 액상 진탕 Li₃PS₄ — 원료 Li₂S 볼밀 (중앙값 1.58 µm) 유래 판상 227 ± 68 nm → **1.1 × 10⁻⁴** · 용해–석출 Li₂S (0.34 µm) 유래 구형 93 ± 34 nm → **1.5 × 10⁻⁴ S/cm** (표 1 · 360 MPa 성형 펠릿 · 온도 · 두께 · 밀도 [미확인]) · 원래 판상 LPS (등가원 1382 nm) 의 2.0 × 10⁻⁴ 는 인용 [26] (같은 측정 아님).
> · 우리 쪽 [우리 산술]: 우리 σ_ionic 폼의 `Cronau(r)` (출처 없는 모델 가정 · `SELF-51`) 를 등가원 반지름 0.0465 · 0.1135 µm 에 넣으면 0.351 · 0.542 (비 0.65) ↔ 실측 비 1.36 — **방향 반대**.  ⛔ Li₃PS₄ (LPSCl 아님) · 크기 = 분말 1 차 입자 SEM 2D 투영 (펠릿 안 입계 크기 아님 · 응집 — DLS Z-평균 6393 nm · PdI 1.000) · 펠릿 밀도 미보고 · 시료 둘 → 폼 판정 근거가 아니라 방향 반례 한 점 · Nyquist 최저점 비 1.77 ↔ σ 비 1.36 도 맞지 않는다 (기하 미기재 [카드 산술]).

> 2026-11-22 추가 — `park2022_am_shape_size_pressure_tortuosity_electron_blocking_al2o3` [Park22] (Appl. Sci. 12 (2022) 12692 · 실험) — **DC 전자 차단 셀 (ΔE 100 mV · SE 층 bulk 만 뺌) 의 복합 전극 이온 tortuosity = 식 (2) (σ₀/σ_eff)·ε = 우리 tau2 (σ₀ 1.74 mS/cm 고정)**: ε_SE 0.32 · 109 MPa 구 12.4 · 판 28.6 · 섬유 47.7 · ε_SE 0.72 4.2–4.6 [판독 그림 4] · 성형압 44 → 655 MPa 구 17.8 → 4.4 · 판 40.0 → 5.5 · 섬유 74.4 → 12.9 [판독 그림 9a] 인데 구 · 판 기공은 20–24 → 15 % — SE 의 전체 부피 몫 +6 % (구) 에 τ ×1/4.05 [카드 산술] → 압력 의존의 대부분이 SE–SE 맞닿음 · 입계 쪽 (저자 해석 [46]) = 우리 ps45 Hertz 망의 협착 몫 73–75 % 와 같은 방향 (판정 아님) · 구 327 MPa τ 8.1 (σ_eff 0.069 mS/cm) ↔ 우리 tau2 5.03–7.24 = 같은 자릿수 (가상 AM · σ₀ · ε 기준이 달라 '맞음' 아님).
> · ⚠ Li | SE 계면 · 층 사이 저항은 빼지 않았다 · ε_SE 0.72 에서 SE 층 빼기 몫이 총 저항의 34–35 % [카드 산술] · 온도 · 셀 체결 압력 미기재 · 크기: 구 10 → 100 µm 에서 τ +22 % (SE 32 % 에서는 큰 AM 이 이온 경로에 이득 없음 · Froboese [36] 와 반대).

> 2026-11-23 추가 — `sun2026_fff_printing_extruded_filament_sph_dry_electrode_preprint` [Sun26FFF] (ChemRxiv 2026 · 동료 심사 전 · 계산만 · 액체 LIB FFF 인쇄 LFP 전극) — **복셀 FVM (0.5 µm · 셀 중심 · 조화 평균 면 · 1 V) 의 σ_Y,app = G·L_Y/A_Y 와 R_Y = 1/G 가 순위를 다르게 낸다.**
> · 원문: *"ideal-contact conditions, excluding additional contact resistance and electrochemical reactions"* (p.22) = 우리 STEP3 와 같은 CONTACT_FREE 가지 (원장 `CL-81`) · 상 σ = 공극 0 · BC 1 · AM 10⁻⁴ S/m (가정 · BC 가 전자망).
> · 같은 ε_tot (43.81 ↔ 43.18 %) · 같은 τ_Y (1.760 ↔ 1.758) 인데 σ_Y,app 가 92.4 % 높다 (X04-75 ↔ R04-75 · p.34) — 그 1.92 배 = 컨덕턴스 1.59 배 × L_Y/A_Y 1.21 배 [그림 8b 판독 · 카드 산술] · 18 구조의 L_Y/A_Y 668–1603 m⁻¹ (2.4 배) · λ 0.75 → 0.85 에서 R_Y 는 아홉 짝 모두 4.9–11.6 % 줄지만 σ 는 넷만 오른다 (p.35).
> · 우리 쪽: 망 σ · STEP3 σ 를 넘길 때 정규화 기하 (판 간격 ↔ 질량 보존 두께 L_mc · 투영 면적) 표지를 값 옆에 두는 외부 사례 · 같은 기공 · τ 에서 전자 σ 가 ±32 % 흔들림 = 전자망 연결은 기공 지표로 안 잡힌다 (*"Total void fraction and pore-transport tortuosity therefore did not capture the electronic differences among these structures"* p.34) · ⛔ 퇴적량 · 경로 길이가 구조마다 달라 층간 방향만의 효과 아님 (p.36) · 실험 대조 없음 · 값 전이 0.

> 2026-12-06 추가 — `chang2026_li_percolation_interfacial_resistance_cathode_diagnostic` [Chang26Rper] (C. Chang · Y. J. Kim · … · J. Jang, Chem. Eng. J. 547 (2026) 180265 · 실험 (pristine 반쪽 셀 EIS 의 TLM 꼴 외삽 R_per · 충전 중 전압 계단 EIS · DRT · XPS) · 12-06 Claude API 묶음) — **LPSCl 양극 복합체의 '퍼콜레이션 저항' R_per 지도: CAM 60 → 90 wt% 에서 10.5–14.8 배 커지고 30 → 70 °C 에서 5.1–7.5 배 준다 (SI Table S2 · 셀 5 개 평균 · 20 점 [카드 산술])**
> · 원문 [인쇄 SI Table S2]: 30 °C 28.2 ± 3.0 → 418.4 ± 35.1 Ω · 70 °C 5.3 ± 1.2 → 55.9 ± 3.1 Ω (CAM 60 → 90 wt% · VGCF 3 wt% · ⌀10 mm · 양극 370 MPa 성형 · 80 MPa 운전) · 수치 문턱은 없다 · catholyte 8.5 µm ↔ ≤ 5 µm 는 σ 보정 뒤 1.2–2.1 배 (온도마다 점 하나 [판독 · 카드 산술]).
> · 우리 쪽 [카드 산술]: 조성 계단 민감도 d ln R/d w 가 80–85 wt% (catholyte 17 → 12 wt%) 위에서 약 2 배로 커진다 — 우리 σ_ion 폼의 부피 % 문턱과 견줄 유일한 꺾임 · 맞출 때는 상대값 (R(x)/R(85 wt%) · 온도비) 만 쓴다.
> · ⛔ 양극 두께 · 부피 % · 계면 면적 미보고 → 절대 σ_eff · 면적 비저항으로 못 바꾼다 · 겉보기 Ea 0.36–0.45 eV 는 우리 산술 (원문은 계산하지 않음) · R_CT 등 계면 저항은 Ω 로만 있다.

### B-Rint ② 문헌 — 탄소 접합 · 복셀 표면적 · 전하 채널 계면 (2026-11-03 신설 · 9 편 · 12-01 +4 = 13 편)

> 공통 한정 (11-03): 탄소 접합 다섯 편은 전부 CNT (SWCNT · MWCNT) — **VGCF–VGCF 접합 측정값은 0 건**이다.  값은 상식 띠로만 쓰고 v0 에 채택하지 않는다 (등록 R §7-2 · v0 범위 동결).

#### 탄소 접합 (VGCF–VGCF 접합 v0 · 분산판 · 긴 접촉 법칙) — 5 편

- **★★★ [Hama22] Hamasaki 2022 Nanoscale (`hamasaki2022_single_parallel_contact_mwcnt_conductivity`) — 나란한 CNT 접합의 *길이 법칙* 을 잰 유일한 실측: 짧은 겹침에서 G ∝ 길이, 수백 nm 넘으면 튜브 본체가 지배.**
  - 문헌 (stated): 15 nm MWCNT 쌍 R_total 이 1/x 에 선형 (x ≲ 50 nm) · 계면 기울기 α = 45 · 270 · 990 kΩ·nm (같은 쌍 양 면이 45 ↔ 270 = 6 배) · 계면 전도도 2 × 10² – 4 × 10³ S/m · 계면↔본체 문턱 √(α/β) 100–300 nm (ρ_CNT 10⁻⁶ Ω m 가정) · 튜브 σ 2–4 × 10⁵ S/m (Fig. 2 · 3 · 4 · SI Fig. S1 · S2).
  - [우리 산술] 그 문턱 = 전송선 전달 길이 λ 의 1.155 배 (같은 기하의 TLM 해 R_lap = (r/2)x + rλ·coth(x/2λ)) · 같은 계면 · 간극 창 · Endo 단섬유 (10⁻⁶ Ω m) 로 Ø0.15 µm 에 옮기면 λ ≈ 0.36–1.7 µm (√(α/β) 0.41–1.9 µm) · 직교 교차 ≈ 0.9–20 kΩ · L_par 단위 길이 (0.30 µm) 의 나란한 접촉 ≈ 48–1,045 Ω.
  - 우리: 길이 법칙 v0 G_j = max(1, L_c/L_par)/R_j,0 · 분산판 v0 (k = ⌈L_c/L_par⌉ 간선 + 섬유 복셀 r′ 56.588 Ω/µm) = **이산 전송선** → 국소 길이당 컨덕턴스 일정 (= 이 논문의 1/α 자리) · 포화는 풀이가 만든다 · 모형 내부 λ_model = √(R_j,0·L_par/(r′_i + r′_j)) = 1.6 · 5.1 · 51 µm (R_j,0 10³ · 10⁴ · 10⁶ Ω).
  - 판정: *"선형 · 포화 없음"* 은 국소 법칙으로 문헌과 같은 꼴 — 총 컨덕턴스가 끝없이 길이에 비례한다는 뜻이 아니다 (`carbon_junction.py:145` 의 *"전달 길이 미검증"* 에 대한 답 = 보정 뒤 L_c ↔ λ_model 보고).  ⚠ 교차 ↔ 진짜 나란한 접촉의 가중은 간극 창 그림 대비 ≈ 19 배 다르다 (A_x/C ≈ 15.9 nm ↔ L_par 300 nm) — 모형 선택 (1저자 Q17) · v1 장부 후보.

- **★★ [Bane19] Banerjee 2019 Sci. Rep. (`banerjee2019_tunneling_tlm_parallel_nanoscale_contacts`) — 우리 분산판 v0 의 *해석 기준*: 나란한 접촉의 TLM 정확해 + 터널 계면.**
  - 문헌 (stated): q = L/λ₀ = √((1 + R̄sh2)/ρ̄c) · Eq. (8) · Rsh2 → 0 이면 R̄c = coth q/q (Eq. 9) · ρc 가 작을수록 전류가 접촉 양 끝으로 쏠림 (Fig. 2) · COMSOL 2D 검증 · CNT–진공–CNT (SWCNT Ø 3 nm · ρ_L 20 kΩ/µm → Rsh 60 Ω/□ · 일함수 4.5 eV · D 0.5–0.8 nm · L 10–100 nm) 에서 Rc 5 kΩ–10 MΩ · V₀ < 0.3 V 에서 전압 무관 · *"As L increases, the dependence of contact resistance on L becomes less significant"* (Fig. 8).
  - [우리 산술] 차원식 λ₀ = √(ρc/(Rsh1 + Rsh2)) · 같은 두 도체 Rc = (Rsh/w)[L/2 + λ₀·coth(L/2λ₀)] · Fig. 8(a) 판독에 맞추면 λ₀ ≈ 0.10 · 0.16 · 0.25 · 0.40 µm (D 0.50 · 0.55 · 0.60 · 0.65 nm) · 그 ρc 를 VGCF (r′ 56.588 Ω/µm) 에 두면 λ ≈ 0.27–1.1 µm (w = 지름) · 1.0–4.1 µm (w = 간극 창 10 nm).
  - 우리: 분산판 v0 = Fig. 1(d) 의 이산판 (접합 간선 = ρc 다리 · 섬유 복셀 = Rsh 사다리) · 모형 λ_model = √(R_j,0·L_par/(r′_i + r′_j)) · 간선 간격 (L_par/2, L_par] 이 λ_model (≥ 0.5 µm @ R_j,0 ≥ 10² Ω) 보다 짧아 전송선이 분해된다.
  - 판정: 명시적 포화 법칙은 **넣지 않는다** (분산판과 이중 계상 · λ = 새 손잡이) — 대신 Eq. (8) 대조 해석 시험 (`scripts/test_carbon_junction.py` · 물리 불변 · 게이트 대상) 이 "포화는 풀이가 만든다" 를 시험으로 고정할 자리.  옴 R_j,0 가정은 접합당 전압 < 0.3 V 면 이 논문 기준 안전 (DC 분극 측정 조건 미확인 · 추정).

- **★★ [Fuhr00] Fuhrer 2000 Science (`fuhrer2000_crossed_nanotube_junctions`) — 교차 (점) 접합의 원전 크기 + "접촉력이 접합을 200 배 바꾼다".**
  - 문헌 (stated): 교차 금속 SWCNT (MM) 4 단자 · 200 K — 200 kΩ (0.13 e²/h) · 다른 셋 0.086 · 0.12 · 0.26 e²/h (투과율 0.02–0.06) · 접합 면적 ~1 nm² · SS 2 단자 하한 0.011 · 0.06 e²/h · MS 저바이어스 T_MS ≈ 2 × 10⁻⁴ (두 자릿수 낮음 · Schottky 190 · 290 meV) · 계산 (5,5)–(5,5): vdW 간격 0.34 nm 면 T_j ≈ 2 × 10⁻⁴, 기판 접촉력 변형을 넣으면 ≈ 0.04 (Fig. 1 · 2).
  - [우리 산술] MM ≈ 99–300 kΩ · SS ≤ 0.43–2.3 MΩ · MS ≈ 32 MΩ · 변형 효과 ≈ 200 배.
  - 우리: L_c ≤ L_par 인 instance = 점 접합 (G = 1/R_j,0) · MPM 은 섬유 접촉 역학을 풀지 않는다 (등록 R 한정어 ⑩) · VGCF = 흑연화 (금속적) → MS 같은 이봉 분포 근거 없음.
  - 판정: 크기는 SWCNT 양자 접합이라 **면적 비례로 VGCF 에 옮기지 않는다**.  가져오는 것은 한정어 — *"R_j,0 는 압밀이 만든 접촉력 · 변형 상태의 묶음 · 다른 압력 · 밀도로 옮기지 않는다"*.  ⚠ Li 2007 의 *"100–400 kΩ"* 인용은 이 논문 MM · SS 의 반올림 — 원값을 쓴다.  (A14 SWCNT sheath 를 접합 모형에 넣는 날에는 MS 두 자릿수 차가 단일 R_j 를 막는다 — 장부.)

- **★★ [Li07] Li · Thostenson · Chou 2007 APL (`li2007_tunneling_resistance_cnt_composites`) — 우리 검출 허용이 *물리 간극이 아님*을 수치로: 터널막 0.1 nm 당 ≈ 10 배 · 1.8 nm 에서 망 절연.**
  - 문헌 (stated): 교차 CNT 사이 균일 절연막의 Simmons 직사각형 장벽 (φ₀ 5.0 eV · K 3.98 에폭시 · 4.5 알루미나 · A_C = d²) · 막 1.0 nm ≈ 100 GΩ · 망이 절연 (σ < 10⁻¹² S/m) 되는 접촉 저항 10¹⁹ Ω ↔ 막 1.8 nm (*"maximum tunneling distance"*) · 모든 접점 같은 R_C 로 p 0.15 vol% 망 σ ∝ 1/R_C (CNT σ 10⁴ ↔ 10⁶ S/m 무관 · Fig. 3) · 막 없는 망 (R_direct contact 4 × 10⁵ Ω) 은 100 % 외삽 7.2 × 10⁵ S/m ≈ 튜브 σ · 임계 지수 1.78–2.14 가 접촉 저항 수준에 의존 (Fig. 4).
  - [우리 산술] 1.0 → 1.8 nm 에서 10¹¹ → 10¹⁹ Ω = 0.1 nm 당 ≈ 10 배 · 우리 tol_ff = min(u, r_f) ≤ 75 nm 는 차단 거리 1.8 nm 의 ≈ 40 배 · 현 세대 묶음 σ_VGCF 결손 (SBE 1/22,634 · DBE 1/3,000) 을 접합-사슬 등가로 읽으면 R_j ~ 1.3 × 10⁶ Ω · ~1.7 × 10⁵ Ω × (ℓ_j / 1 µm) (읽는 눈금 · 사다리 · 문턱을 이것으로 고르지 않는다).
  - 우리: 모든 VV instance 같은 R_j,0 (Li 와 같은 가정) · PTFE 덮인 접합 P0/P1 이진 = 이 논문 터널 곡선의 두 끝 (막 ≈ 0 ↔ ≳ 1.8 nm) · SE 막은 표현 없음 (R_j,0 에 묶임) · ÷10 섬유 σ 감도 팔 (설계 §1-2 #21).
  - 판정: ① 한정어 — *"instance 검출 = MPM 경로 위치 불확도의 기하 근접 · R_j,0 = 검출 쌍 전체의 간극 · 막 분포 묶음"* (등록 R ⑩) ② 근거 문장 — *"P0 · P1 = 터널막 두께 연속 곡선의 두 끝"* (등록 R ⑱) ③ 접합 지배 (Fig. 3) 면 ÷10 감도 팔에서 σ_e 가 거의 안 움직이는 것이 정상 — 크게 움직이면 그 침대는 섬유 · 혼합 지배이고 R_j,0 식별이 약해진다.

- **★★★ [Nirm09] Nirmalraj 2009 Nano Lett. (`nirmalraj2009_swcnt_network_junction_resistance`) — "망 σ ∝ 1/⟨접합 저항⟩" 의 실측 + 같은 튜브라도 접합이 상태값이라는 증거.**
  - 문헌 (stated · Fig. 3 평균은 그림 라벨): C-AFM 계단으로 잰 SWCNT 망 접합 평균 — pristine 98 (단일끼리 1.2–1.8 nm) · 230 · 294 kΩ · 2.7 MΩ (큰 다발 7–14 nm) · 질산 34 · 112 · 209 · 1,112 kΩ · 1000 °C 열처리 470 · 1,247 · 2,006 · 6,826 kΩ · 단일 튜브 σ (4.4 ± 1.6) × 10⁷ → 산처리 (5.6 ± 1.2) × 10⁷ S/m (+~30 %) · 필름 σ_DC 2.2 · 6 · 0.9 × 10⁵ S/m 가 1/⟨R_J⟩ (큰 다발) 에 원점 직선 — σ = 6.34 × 10¹¹/R_J (Fig. 5).
  - [우리 산술] 단일 튜브 1.5 µm 저항 ≈ 17 kΩ ↔ 접합 98 kΩ (≈ 6 배 · 접합 지배) · 처리 배수 ÷1.4–2.9 · ×2.5–6.8 · 다발 D/A = 27 배 · 우리 섬유 조각 (r′ 56.588 Ω/µm × ℓ_j ~1 µm ≈ 57 Ω) 대비 R_j,0 ≳ kΩ 면 이 논문보다 더 접합 지배.
  - 우리: R_j,0 한 점 (SBE 1.63 mS/cm) 보정 → DBE (재압밀 · SDCP 1 µm · PTFE 0.5) 예측.  VGCF 는 개별 섬유로만 표현 (응집 · 다발 개념 없음).
  - 판정: 단일 손잡이의 성립 조건 셋 = **접합 지배 · 형태 인자 고정 · 접합 상태 (화학 · 응집 · 막) 같음** (이 논문 Eq. 2 의 구조).  첫째는 보정 뒤 소산 분담 (`carbon_junction.py:2683` `dissipation_share`) + ÷10 감도 팔로 확인 가능 · 둘째 · 셋째는 SBE → DBE 전이의 숨은 전제 → 등록 R 한정어 ② 에 *"그 침대의 접합 상태를 묶는다 (같은 SWCNT 에서 처리 · 다발이 2–30 배)"* 를 붙일 후보.

#### 탄소 접합 추가 — 2026-12-01 Claude API 묶음 4 편 (메인 세션 PDF 대조 뒤 · 공통 한정 = 위와 같다: VGCF–VGCF 측정값 0 · 상식 띠로만)

- **[Li26] Li 2026 AIP Adv. 16, 025311 (`li2026_insitu_em_mwcnt_contact_transport`) — in situ SEM 으로 같은 MWCNT 한 쌍의 교차 접합 R_c 를 여섯 형태에서 잰 실측.**
  - 문헌 (그림 안 인쇄값): 3.8 × 10⁴ · 5.6 × 10⁴ · 4.4 × 10⁴ · 2.2 × 10³ · 1.3 × 10⁴ · 2.6 × 10⁴ Ω — 진공 · 하중 없음 · 전류 이력 섞임 · 같은 쌍에서 ≈ 25 배 흩어진다 · 보고된 접촉 8 건 가운데 열린 접합 1 · 두 시험 사이 평균 70.5 % 감소 (저자 해석 = 줄 가열 · 원인은 가르지 못한다).
  - [카드 산술] 중앙값 ≈ 3.2 × 10⁴ Ω · 로그 평균 ≈ 2.0 × 10⁴ Ω (12-01 고침).
  - 우리: 직교 교차 R_j 의 상식 띠 — 위 [Hama22] 환산 직교 교차 ≈ 0.9–20 kΩ 과 같은 자릿수 · VGCF 아님 · 하중 없음 → v0 채택 아님.
- **[Wang25] Wang 2025 ACS Appl. Electron. Mater. 7, 1192 (`wang2025_intertube_tunneling_contacts_cnt_fiber_conductivity`) — 2D 전송선 (TLM) + Simmons 터널 접합 · 직병렬 저항망으로 CNT 섬유 σ 를 접합 통계로 푼 모형.**
  - 원문 내부 불일치 (카드 §14a): 같은 조건 (D 0.5 nm · Lc 70 nm) 의 Rc 가 Fig. 8 ≈ 65–68 kΩ ↔ Fig. 10–11 ≈ 17 kΩ · 인쇄된 Eq. 6 이 사슬 길이를 거의 두 배로 센다.
  - 우리: 접합 저항 분포 → 섬유 σ 의 통계 꼴 참고 (우리 R_j 는 접합마다 같은 R_j,0 · 분포 없음).
- **[Xu26] Xu 2026 Polym. Polym. Compos. 34 (`xu2026_dem_cnt_polymer_composite_conductivity`) — DEM (구 사슬 CNT) + 거리 3 영역 터널 저항망의 고분자 복합체 σ.**
  - 문헌: 문턱 ≈ 0.5 vol% · 실험과 최대 ≈ 6 배 차 (0.4 vol% 만 1.4–1.7 자릿수) [카드 산술 · 12-01 고침] · 정렬이 중간 (≈ 20°) 일 때 σ 최대.
  - 우리: DEM 섬유 + 망 σ 의 같은 꼴 선례 (매트릭스 = 고분자 · 우리 = 황화물 SE 복합 양극).
- **[Tar26] Tarasevich & Eserkepov 2026 EPL 153, 51001 (`tarasevich2026_random_nanowire_network_2d_quasi3d_conductivity`) — 무작위 나노선 망 σ 의 2D ↔ 준 3D 평균장 식 비교 (Δ = R_w/R_j).**
  - 원문 내부 불일치 (카드): Fig. 3c 의 Q3D 점 ≈ 0 ↔ 식 (2) 를 Δ = 10⁻⁶ 로 풀면 nl² = 80 에서 7.07 · p.4 의 '접합 지배 (Δ ≫ 1)' 는 정의와 반대 (접합 지배 = Δ ≪ 1).
  - 우리: 접합 지배 ↔ 섬유 지배를 가르는 무차원 수의 꼴 — 우리 λ_model · '접합 지배' 성립 조건 (위 판정) 과 같은 질문.

#### 복셀 표면적 추정 (계단 면적 · CNC 면적 정규화 · MPM 피복) — 4 편 (11-16 MV 1993 원전 +1)

> ⭐ **2026-11-03 추가 — [Windreich03]: "복셀 면을 세면 곡면 넓이가 크게 과대" 의 문헌 합의 원점 (MV 9-부류 가중) — 우리 STEP4 · r1 · 면 걷기 피복은 가중 없는 면 세기다.**
> (`papers/windreich2003_voxel_based_surface_area_estimation.md` §3 · §7 · §적용 후보; ⚠ **MR 뇌 영상 · 디지털화 규칙 미기재 · 면 세기 편향의 숫자는 없음 (정성 "much greater")**)
> - **같은 질문**: 연속 곡면을 복셀로 바꿨을 때 넓이를 어떻게 세나. MV (Mullikin–Verbeek 1993, 이 논문이 인용) 는 표면 voxel 을 노출 면 배치로 9 부류로 나눠 W₁ 0.894 · W₂ 1.3409 · W₃ 1.5879 · … 로 가중 (평면 CV 2.33 %) — 면 1 개 노출 voxel 을 0.894 로 깎는 것 자체가 *"면 = h²"* 가 틀렸다는 뜻이다.
> - **우리 쪽 대응**: STEP4 `A_face = vox²` (`scripts/step4_dyn.py:1134`) · r1 면 막 `face_rint` (`scripts/step3_sigma.py:362`) · `am_surface_patches` (`:4832`) — 셋 다 **가중 없는 면 세기** (docstring 이 *"~1.5× 과대"* 를 이미 적는다).
> - **가져올 것 = 시험 설계**: 무작위 중심 50 개 · 반경 사다리 · 물체/배경 평균 · 비등방 (타원체) — 구 반경 2 에서도 평균 오차 < 1 % (figure-read +0.97 %) · CV 4 % → 0.5 % (r 2 → 5). 우리 진단 사양 = [Lindblad05] 블록.
> - ⚠ 국소 추정기 = multigrid 수렴 없음 (저자) · S1–S6 가중은 원전 미확인 (MV 1993 카드 없음).

> ⭐⭐ **2026-11-03 추가 — [Lindblad05]: 면 세기 편향의 크기 (평면 L1 = 1–√3 · 등방 1.5) 와 2×2×2 가중이 그것을 1 % 안으로 줄이는 범위 — 그리고 ①′ CNC 는 "추정기" 가 아니라 참값 정규화다.**
> (`papers/lindblad2005_surface_area_weighted_local_configurations.md` §3 · §7-2 · §7-3 · §7-4 · §적용 후보; ⚠ **이진 · Gauss 디지털화 · 국소 (multigrid 수렴 없음) · "1.5" 는 식 18 + 우리 산수 · pilot 값은 scratch 1 회 계산 (인용 전 리포 진단으로 재현)**)
> - **크기 (원문 + 우리 산수)**: 평면 하나의 면 수 / 넓이 = **L1 = |nₓ|+|nᵧ|+|n_z|** (식 18 이 m-cube 수로 같은 식) → 축 정렬 1.000 · 대각 √3 · **등방 평균 1.5** (구는 1.5 로 수렴). Lindblad `Table 2` 가중: 평면 불편 · **CV 1.40 % · 최악 −7.3 %** (정렬 평면) · 구 r 10 **1.0000 · CV 0.24 % · max 1.37 %** · r 100 CV 0.009 % (`Table 3`).
> - **우리 r/h 에서 (pilot · `_ball_cells` 와 같은 닫힌 구 Gauss 디지털화)**: 구 면 세기 **1.45–1.50** (r/h 1.67–40) · Lindblad **0.999–1.006** · 두 구 접점 원판 support/참 = **L1 × (1 + 가장자리 5–25 %)** (a/h 8.7 → 2.9) · a/h ≈ 1 은 sd 20–40 % (넓이를 말할 수 없는 해상도).
> - ★ **CNC 의 자리**: r_face = r·N_c^ref·h²/A_true 는 접점마다 **해석 원판 넓이로 총량을 맞춘다** (`iface_rface_ohm_cm2` `scripts/step3_sigma.py:1751-1756`) → 총량 편향 0 (국소 추정기의 최선 최악 3.98 % 보다 강한 보장). 기존 기록 `support_over_true` (`:1651-1652`) 가 접점별 면 세기 편향 그 자체 · 남는 문제는 국소 분포 (RINTG-02 13.97 %) 와 a < h — 이 문헌들은 그 둘을 풀지 않는다.
> - ★ **면 세기 "비율 상쇄" 는 방향 무작위 가정**: 압축축 쪽 모자 (|n_z| ≥ cos 30°) 피복은 면 세기로 **−9.1 %** (손계산 1.363/1.5 = 0.909 · pilot 0.909), 40–50° 띠는 **+7.1 %** → STEP4 반응면 비율 · VX1 f_cov · MPM 피복 메모 C(b) 의 면 걷기에 한정어. AM 은 해석 법선이 있으니 1/L1(n) 또는 |n_k| 가중이 0.3 % 안 (r/h ≥ 6.7, pilot).
> - **진단 사양** (값 채택 없음 · 합격선 없음): 새 `scripts/diag_voxel_area_bias.py` — 구 (SE 0.25–1.5 · AM 1–6 µm × h 0.115–0.4) · 두 구 접점 (생산 `am_iface_ledger` 를 그대로 불러 support_over_true vs L1) · 방향 상관 · 실침대 m-cube census. 자기시험 = 정렬 평면 (면 1 · Lindblad 0.927 · Ziegel 0.9602) · 큰 구 Ziegel C(s) 재현.
> - ⚠ 해석 넓이로는 L1 법칙 · 축별 법칙이 **둘 다 정확** (pilot 0.9998 / 1.0000) — D11 은 넓이가 아니라 면 사이 전류 분배 문제 (Codex Q2-b 와 같은 결론 · T2 MMS 로).

> ⭐ **2026-11-03 추가 — [ZiegelKiderlen10]: 2×2×2 국소 넓이 추정의 바닥 = 점근 최악 3.98 % (증명) · 같은 배치 수로 법선 분포 (이방성) 까지.**
> (`papers/ziegel2010_surface_area_measure_digitizations.md` §3 · §7 · §적용 후보; ⚠ **점근 (t → 0) 결과 · 평행이동만 무작위 · 이진 · 작은 r/h (< 3) 에서 성립 안 함 (pilot)**)
> - **바닥**: 배치 가중합의 점근 최악 상대오차 최솟값 **0.0398** — 기존 Lindblad 2005 · Schladitz 2006 **7.3 %** · Lindblad–Nyström 2002 **12.8 %** (등방 +8.8 %). 최적 가중 λ̄ = (sr, 1.3579, 2.3519 − sr, 0.9602, s(1 − r)), 0 ≤ r ≤ 1, 1.6631 ≤ s ≤ 1.7452 (`Table 2`).
> - **등방 편향**: 최적 가중은 구에서 **C(s) = 1.0066–1.0123** (원하면 나눈다) — 진단 구현 검증 상수 (pilot 1.0064 / 1.0124 ✓). 입자 방향이 무작위인 우리 침대에는 **등방 불편인 Lindblad 쪽 기준**이 맞다.
> - ⚠ **작은 구에서 붕괴**: r = 0 선택 (형 1 가중 0) 은 r/h 1.67 에서 −14 %, 1.0 에서 −40 % (pilot) — 작은 구는 형 1 (c₁) 이 지배. 우리 SE (r/h 0.6–10) 에는 Lindblad 가 안전.
> - **MPM 피복 메모에 주는 것**: 점근 항등식이 **부피 문턱 디지털화**에도 성립 (MPM 셀 n/8 ≥ ½ 판정과 같은 부류 — 단 가중치가 그대로 옮는지는 미증명) · 조각 상수 모형 (50 칸) 으로 **법선 분포를 배치 수만으로** 추정 → 피복 비율의 방향 상관 (면 세기 −9 / +7 %) 을 법선 없이 검사할 도구.
> - CNC (참값 정규화) 는 이 바닥 밖 — 바닥이 걸리는 자리는 **해석 넓이를 모르는 계면** (MPM 변형 뒤 SE–SE · 실침대 면 걷기 절대 넓이).

> ⭐ **2026-11-16 추가 — [MullikinVerbeek93]: MV 가중의 원전 — 위 [Windreich03] 블록의 "S1–S6 가중은 원전 미확인" 을 닫는다 · 면 세기 "1.5×" 에 두 번째 원문 근거.**
> (`papers/mullikin1993_surface_area_estimation_digitized_planes.md` §0-1 · §3 · §7 · §8; ⚠ **이진 두 상 · 입방 격자 · 6-연결 · 볼록 구와 평면만 · 불편은 무작위 방향 평균에서만 · S4–S6 은 도출이 아니라 공간 격자 값 · S7–S9 가중 없음 · 원기둥 물체 시험 없음 (원기둥 = 평면 시험의 넓이 1 창)**)
> - **도출**: 법선을 1/48 구면 조각에 균일 · 평면 교점 균일로 두고 넓이 1 평면 조각의 추정 Â(n) = W₁(n_x − n_y) + W₂(n_y − n_z) + W₃ n_z (식 7c) 의 치우침 β = 0 (식 7a) 아래 평균 제곱 오차 (식 7b) 최소 → 식 (8a)(8b) → **W₁ ≈ 0.8940 · W₂ ≈ 1.3409 · W₃ ≈ 1.5879 · 평면 CV 2.33 %** (p.10 · 3×3×3 chamfer 거리와 같은 식 — Verwer 1991).  카드가 (8a)(8b) 계수 15 개 · 최적값 · σ 0.023252 를 다시 적분해 재현.
> - **면 세기 · 복셀 세기의 크기 (원문 + 카드 산술)**: 표면 복셀 하나 = 1 → **16.8 % 과소** (불편 1.2031 · p.11) · 공간 격자 (노출 면 × 2/3) → β = 0 · σ **0.10163** (p.11) ⇒ **노출 면 그대로 = 등방 평균 1.500 배** (식 8a 의 1·0.372249 + 2·0.249072 + 3·0.209869) · 방향별 1–√3 · 구에서는 공간 격자 상수 −1.06Δ² (p.12) 로 **1.5 × (1 − 1.06Δ²/4πr²)** — [Lindblad05] 의 pilot 면 세기 (1.453–1.4997 @ r/h 1.67–40) 와 같은 크기.  우리 STEP4 `A_face = vox²` · r1 면 막 · `am_surface_patches` docstring *"~1.5× 과대"* 의 원문 근거.
> - **구 · 물체 · 배경 평균**: 물체만 Error = −4.116 r + 2.610 Δ² (Fig. 6 · 우리 SE r/h 1.7–10 이면 −12 … −3 %) → 물체에 6-연결된 배경 복셀과 평균하면 상수 **+0.527Δ²** (Fig. 7(a) · 다른 가중 −1.06 · −0.457Δ²) · CV = 12.539 r^−1.578 % (Table 2) · 시험 범위 r ≈ 3–40 Δ [판독].  [Lindblad05] pilot 의 "MV 물체" 열은 이 직선과 r/h ≥ 5 에서 0.0005 안.
> - ★ **방향이 정해진 계면에는 "불편" 이 없다**: 식 (7c) 로 한 방향 평면 = **−10.6 % (축 정렬) … +3.0 %** [카드 산술] · 면 세기 1–1.732 · 해상도로 안 줄어든다 (p.15 평면 CV 바닥) → ①′ 근축면 원판 · 압축축 피복 모자 = 해석 법선 가중 쪽 ([Lindblad05] §7-4 와 같은 결론).
> - **해상도 규칙 (평판)**: Fig. 5(b) 판독 — 최적 가중의 σ 가 바닥 0.0233 의 +10 % 안에 드는 것은 지름 방향 표본 ≈18.5 개부터 (10 개 0.033 · 5.4 개 0.062) · 위치 잡음은 두 가중에서 같고 ∝ 표본^−1.4 [카드 산술] → 접점 원판 (a/h 1–9) 넓이를 개별로 인용하지 않는 근거.
> - **세 상 (AM · SE · 기공) 은 원문 밖** — 노출 면을 SE · 기공에 나누는 규칙은 [Windreich03] 의 (p/P)·W_i 가 후속.  S7–S9 (1 복셀 판 · 선 · 점) 는 가중 없음 = 미해상 표지.

#### 전하 채널 계면 (입계 · voxel 면 조건 선례 · SE–SE 다음 트랙) — 1 편

> ⭐⭐ **2026-11-03 추가 — [Neumann21GB]: 입계를 얇은 상이 아니라 *입자 사이 복셀 면의 계면 조건*으로 넣었더니 입계가 σ_eff 를 지배했다 — [Islam26] 의 음성 사례와 짝을 이루는 양성 선례, 그리고 Ketter 가 남긴 "전하 채널 계면저항" 빈칸의 출판 선례.**
> (`papers/neumann2021_garnet_3d_structure_grain_boundaries_li_transport.md` §0 · §3 · §7 · §10; ⚠ **garnet LLCZNO 소결 세라믹 · Li 금속 3층 셀 · 실험은 같은 그룹 앞선 자료 · 다공 쪽 일치는 bulk σ 2차 조정 뒤 · 격자 수렴 미기재 · 표 오기 다수 (F ×10 · R = Rydberg)**)
> - **같은 층위 = 우리 STEP3 + 계면항**: FIB-SEM 재구성 → watershed 입자 분할 (0.1 µm) → 0.5 µm voxel · 입자 색이 다른 이웃 면에 **i_GB = i₀₀^GB · 2 sinh(Δφ̃/2RT)** (식 9) ∥ 이중층. 선형 극한 = **면 직렬 ASR R_GB = RT/(F i₀₀) = 3.74 Ω cm² @300 K** (`derived(ours)`, i₀₀^GB 6.91 × 10⁻³ A cm⁻²) — 우리 r1 `g = vox²/(vox/2σa + vox/2σb + r′)` (`scripts/step3_sigma.py:205`) 과 같은 꼴. SE\|SE 는 우리 쪽 RINT-01 로 금지 (SE 번호 없음 · 다음 트랙 S1–S6).
> - **결과**: 구조만 σ_eff 7.69 × 10⁻⁴ (치밀) → 1.1 × 10⁻⁴ S cm⁻¹ (56 %) · 입계 포함 2.1 × 10⁻⁴ → **8.6 × 10⁻⁶** ↔ 실측 ≈ 5.17 × 10⁻⁶ — 입계가 깎는 배수 3.7 × (치밀) → 12.8 × (56 %) (`derived(ours)`) · 다공일수록 입자 작고 (3.1 vs 4.6 µm) 경로 길어 입계 지배.
> - **[Islam26] 와의 대조**: 같은 질문 (복셀/연속체에 입계를 어떻게) — Islam = 두께 ≥ dx 의 상 → 효과 0 · Neumann = 면 조건 → 지배적 + 실험 자릿수 대조 ⇒ 위 [Islam26] 블록의 *"면 컨덕턴스 형이 격자-독립적"* 을 양성 쪽에서 받친다.
> - **값은 안 옮긴다** (garnet 소결 입계 ↔ LPSCl 냉간 압착 · i₀₀ 수동 조정 · 다공에서 × 0.5–0.75 가 더 맞음) · **보정 설계는 옮긴다** (치밀로 맞추고 다공으로 예측 = 우리 SBE 보정 / DBE 홀드아웃) — 단 Neumann 은 **입내 σ_bulk 를 치밀 EIS 의 bulk 호에서 따로** 얻었다. LPSCl 은 RT 에서 bulk·입계 호가 안 갈리고 우리 SE 3.0 은 펠릿값 (`CL-91`) ⇒ ④ (입력 σ 규약) 이 먼저 (v2 §3-9 S5 와 같은 결론).
> - **면적 3 편과의 연결**: 입계 플럭스가 voxel 면마다 걸리므로 입계 넓이 = 면 세기 (등방 ≈ 1.5×) → 적합된 i₀₀^GB 는 "면 넓이당" (해상도에 묶인 상수 — [Ketter25RN] ITR 과 같은 교훈). `Table 1` A_spec,GB 가 구 등가의 2.8–3.3 배 (`derived(ours)`, 계산법 미기재).
> - **[Hamann26] J₀₀ 앵커 확인**: i₀₀^Li = 2.59 × 10⁻² A cm⁻² · T 300 K (`Table S4`) ✓ — 단 식 1 은 i₀₀ c_SE^α 이고 값은 Han ALD 계면 1 Ω cm² 의 선형 환산 (RT/F ÷ 1 Ω cm² = 0.0259, 추론).

> 2026-11-12 추가 — `benhadjali2025_cgmd_calendering_to_3d_electrochemistry_assb_cathode` — GeoDict 복셀 (접점 = 복셀 융합 · 협착 항 없음 = 우리 STEP3 와 같은 CONTACT_FREE 부류 · CL-81) 위 SE 상 f = δ_ion/δ_bulk = 0.0024 → 0.0064 → 0.0144 (δ_ion 0.0030 · 0.0080 · 0.0180 mS/cm [판독 그림 8b] ÷ δ_bulk 1.25 mS/cm) · τ_g = √(φ_SE/f) 10.2 → 6.21 → 4.30 [판독] (식 (7) 재현 = Cal20 · Cal35 1 % 안 · Cal0 9 %) · δ_e 0.24 → 0.31 mS/cm (σ_AM 0.005 · σ_CBD 15.93 S/m) — ⚠ 같은 구조를 쓴 원 논문 (alabdali2023 카드 판독 2.43 → 3.15 S/m = 24.3 → 31.5 mS/cm) 과 ≈100 배 (비 1.30 ↔ 1.29 는 같음) · ⚠ 같은 논문의 COMSOL 전기화학 입력은 σ_AM 100 · σ_CBD 200 S/m · σ_SE 0.7 (표 S2) — 수송 계산과 전기화학이 다른 물성 위 · 절대값 인용 금지 · 우리 쪽 교훈 = STEP3 · STEP4 가 같은 σ 표를 쓰는지 매니페스트로 보인다.

> 2026-11-12 추가 — `kawaguchi2018_dry_coating_model_se_particle_powtec` — **절연 껍질이 AM–AM 전자 경로를 끊는 크기와 그 압력 문턱 (모델 물질 · 절연 게스트 Na₂SO₄)**: 압분체 DC 저항률 (다이 안 · 세로 방향) 360 MPa 에서 NCM 35 · 진동 혼합 3.1×10² · 막자 혼합 3.7×10² · 건식 코팅 **3.1×10³ Ω·m** [판독 Fig. 8a · 로그 축 ±8 %] · 게스트 질량분율로 나눈 증가 R_inc (식 1) 0.096 · 0.122 · **1.51** ×10⁴ Ω·m [판독 Fig. 8b] = 코팅이 두 혼합의 16 · 12 배 [카드 산술].
> · ★ 압력 의존 (원문은 논하지 않는다 · 판독): 코팅 분말은 **100 MPa 까지 2–3×10⁵ Ω·m 로 버티다 200 MPa 에서 2.8×10⁴ · 360 MPa 에서 3.1×10³** — 코팅 / 진동 혼합 비 22 (≈15 MPa) → ≈480 (100 MPa) → 10 (360 MPa) [카드 산술 · 가려진 표지 ±15 %] ⇒ 껍질 뒤의 AM–AM 전자 접촉이 100–200 MPa 사이에서 열린다는 그림 [카드 해석] — 우리 σ_e (AM–AM 접촉망 · Stage 22.5 · 탄소 없는 침대) 를 코팅 침대에 쓸 때의 시험 꼴 = 압력 사다리.
> · ⛔ 이온 채널 없음 (Na₂SO₄ 는 이온 전도 없음) · 전도도 환산 (NCM111 압분체 0.29 mS/cm @ 360 MPa [카드 산술]) 은 공극 · 누른 채 여부 미기재 — 물성값으로 쓰지 않는다 · 저항의 반복 · 오차 자료 없음 (*"good reproducibility"* 한 줄).

> 2026-11-13 추가 — `chouchane2019_innov_voxelization_multiphase_meshing` [Chouchane19] — 화소 = 상 코드 노드 · 모든 상 한꺼번에 사면체 (계면 면 적합) → **같은 상 입자는 융합 (접촉면 · 접촉 저항 없음) = 우리 STEP3 복셀 FV 와 같은 CONTACT_FREE 부류 (CL-81)** [카드 해석] — 이 메싱을 거친 COMSOL 수송 · 전기화학 (benhadjali2025 · 2026 · zhang2023 · ngandjong2021 계열) 을 읽을 때 CF 표지를 붙인다 (접촉망 FULL 과 비교 금지).
> · 피복 [인쇄 표 1]: AM 표면 CBD 36.2 % · 전해질 63.8 % (합 100 %) — 분리면 (Nielson–Franke) 삼각형 넓이라 복셀 면 세기 ([Windreich03] · [Lindblad05]) 와 다르지만 넓이 정확도 · 해상도 의존은 미시험 → 위 '복셀 표면적 추정' 3 편과 견줄 숫자 없음.
> · ★ 축소 (precision) 의 대가는 부피가 아니라 연결성: Fig. 3 (precision 1 ↔ 5) 단면 면적 몫 변화 ≤ 0.011 인데 CBD 최대 2D 조각 0.077 → 0.049 · 조각 16 → 20 [판독 · 2D · 그림 화소] → 수송 넘김 점검에 상별 연결 성분 · 관통을 더할 근거 (카드 §8 단계 7).

> 2026-11-13 추가 — `greenwood1966_constriction_resistance_microcontact_cluster_real_area` [Greenwood66] — **우리 접촉망 Holm 간선 (R = 1/(2σa) · 전극 경계 1/(4σa)) 의 원형 식과 그 정의역**: 반무한 두 도체가 반지름 a 원으로 닿으면 ρ/2a · 한 몸 ρ/4a [인쇄 p.1621–1622] · n 개 미세접촉 군집 = 평행 항 ρ/2Σa + 상호작용 항 (≈ ρ/2α · α = Holm 반지름 ≈ 군집 크기) — '접촉끼리 독립' (평행 항만) 은 군집 크기 l ≫ Σa 일 때만 [인쇄 p.1623] · 10 점 무작위 배열: 독립 0·106 ↔ 연립 해 0·174 (×1·64) · 간격 절반 0·240 [인쇄 그림 2 · 판독 배치로 0·1736 · 0·2382 재현] · 76 점 배열 a 0·02 → 0·5: 실면적 ×625 인데 저항 ÷4·18 [인쇄 표 2 · 식 (3) 으로 재현].
> · ⛔ 원문은 **한 접촉 면 안 군집 · 평행 전류** 만 다룬다 — 우리 망의 서로 다른 접촉 (한 입자에 들고 나는 전류) 사이 상호작용은 원문 가정 밖 (p.1622) ⇒ 우리 '접촉마다 독립 직렬' 의 오차 부호 · 크기는 이 논문으로 못 정한다.  우리 DEM 겹침 (순수 SE ⟨δ⟩ ≈ 지름 11 % → a ≈ 0·33–0·46 R · CN 3–7 → 한 입자 Σa ≈ 1–3 R ↔ 입자 2R) 은 원문 기준으로 상호작용이 독립 항과 같은 자릿수인 구간 [카드 산술 · 정성] — 협착이 수송 tortuosity 의 73–75 % (ps45 Hertz) 라 결과 전 등록한 시험 (STEP3 작은 입자 군 ↔ 접촉망) 으로만 정한다 [카드 해석].
> · 전도 면적 = 겉보기 면적: 저항 · 경도 (F/H) · 압흔 관찰 면적이 서로 맞는 것은 모두 겉보기라서 (Bowden and Tabor 1954 인용) · 하중에 비례한다는 증거가 있는 것도 겉보기 면적 (실면적 비례는 *"doubtful"* · p.1630) → Stage-E Tabor F/H 를 전도 면적으로 쓰는 쪽을 받친다 [카드 해석 · 금속] · 절연 막에 작은 틈이 많으면 막 없는 것과 거의 같은 저항 (값 없음) → PTFE · 코팅 개구율을 컨덕턴스 비례로 두지 않는다.

> 2026-11-16 추가 — `chouchane2021_innov_webapp_stochastic_generation_meshing` [Chouchane21] (Chouchane · Franco, Batteries & Supercaps 4, 1451–1456, 2021 · 9 호 · Concept · INNOV 웹 앱 (GUI) · 계산 · 실험 없음 — 예시 = 액체 LIB NMC-111 + CBD · ASSB 예는 입력값만) — **CBD 를 '전해질 화소 하나씩' 바꿔 자라게 하는 생성 규칙 (SI p.3 · 그림 S2) → 탄소 + 바인더 상의 형상 · 연결성 · 표면적의 척도 = 해상도 그 자체** [카드 해석] — 우리 STEP3 첨가제를 화소 단위로 찍을 때와 같은 부류 (CL-25 · SDCP 점 스탬프 표현 부피 18.1 배 변동 [우리 · CLAUDE.md]).
> · 메시는 상 라벨뿐 (같은 상 입자 융합 · 입자 번호 없음 · .mphtxt 선택 = 상 도메인) — [Chouchane19] 과 같은 CF 부류 · Rint ② 의 SE 번호 · 탄소 번호를 실어 나를 길이 없다 [카드 해석].
> · 해상도 · Precision = 사용자 선택 (화면 0.25 · 0.33 · 0.5 · 1 µm) · 수렴 · 계단 매끄럽게 하기 언급 없음 · 요소 0.18–0.49 / 화소 (계면 가늘게) [그림 글자 · 영상 관찰 · 카드 산술] — 이 메시 위 계면 넓이 · 피복 · 협착은 화소 계단을 그대로 물려받는다.

> 2026-11-16 추가 — `sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` [Sonzogni24] (액체 LIB 양극 · DEM 구조 위 Moulinec–Suquet FFT · 값 전이 0) — **복셀 상 규칙이 얇은 도체 상의 부피를 부풀린다 (실례)**: 복셀 (0.5R_p)³ = (0.17 µm)³ · 시료 200 × 200 × 50 µm³ (≈ 4.07 × 10⁸ 복셀 [카드 산술]) · 섞인 복셀 = 중심의 상 · *"If a voxel is on the edge of a particle, it is identified as CBD phase"* (p.9) · 표 4 CBD 100 · NMC 10⁻² · 전해질 10⁻⁵ mS/cm (조정값) → FFT λ_el 7.8–8.3 → 10.6–11.4 mS/cm [판독] 가 실제 CBD 부피 (φ_CBD = (1 − ε)·2/22 = 0.060 · 0.070) 의 Wiener 병렬 상한 6.0 · 7.0 mS/cm 를 넘는다 → 격자 CBD 부피 ≥ 실제의 1.3–1.6 배 [카드 산술 · 추론].
> · 우리 쪽: SDCP 점 스탬프의 표현 부피가 격자에 따라 참값의 4.31 → 0.238 배로 움직인 것 (`CL-25`) 과 같은 종류 — 탄소 (VGCF) · 첨가제처럼 복셀 몇 개 두께의 상은 '상별 표현 부피 ÷ 참부피' 를 σ 와 같이 보고한다 · 원문은 복셀 오차 '< 5 %' 를 Ref. [3] (Kwade 2018 생산 총설) 로 대신했고 수렴 시험이 없다 · 전류는 CBD 껍질망으로 흐르는데 식 (20) 은 λ_el ∝ φZλ_NMC (계수 0.27 → λ ≈ 9.0 mS/cm · 표 4 와 맞지 않음 [카드 산술]).

> 2026-11-22 추가 — `kim2013_mixing_method_dry_wet_ball_mixer_lco_li2s_p2s5_composite_cathode` [Kim13] — **EIS '계면 저항' 은 분포 의존 양**: 같은 조성 (LiCoO₂ : 78Li₂S·22P₂S₅ : Super P = 39 : 59 : 2) 에서 혼합만 바꿔 중간 주파수 반원 (AM–SE 전하 이동 · 배정 = 인용 [11]) 이 1 사이클 충전 1345.3 → 754.7 → 407.1 · 방전 1992.2 → 1350.2 → 502.7 (표 2) = 방법 1 ÷ 3 3.3–4.0 배 · 1 → 10 사이클 +11–37 % [카드 산술] → 계면 항을 실측 EIS 에 맞출 때 같은 미세구조 (같은 혼합 이력) 를 전제하거나 모델이 분포를 함께 내야 한다 [카드 추론].
> · ⛔ 표 2 단위 'Ω' ↔ 그림 5 축 'ohm·cm²' (같은 크기 · 전극 2.01 cm² [카드 산술]) → 면적 계면 저항 값으로 쓰지 않는다 · 비만 쓴다 · 맞춤 회로 · 주파수 범위 미기재 · LiCoO₂ (코팅 언급 없음) – 황화물 유리세라믹 계 · 압력 해제 뒤 코인셀.

> 2026-11-22 추가 — `zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane` [Zhang21Mem] (Z. Zhang … X. Yao, Nano Lett. 21 (2021) 5233–5239 · 실험 · Li₅.₄PS₄.₄Cl₁.₆ = 우리 DFT modelc 명목 조성 · 값 전이 0) — **PTFE 0.2 wt% 섬유망 건식 막의 σ 는 같은 SE 분말 펠릿의 ×0.78 (25 °C · 인쇄 8.4 / 10.8 mS cm⁻¹)** · 빼기 없는 두꺼운 펠릿 둘 (분말 1.90 mm ↔ 막 재료 1.65 mm) 도 ×0.79 [판독 · 카드 산술] ↔ PTFE ≈0.15–0.17 vol% (밀도 가정) 의 희박 Maxwell 부피 배제 −0.22 ~ −0.25 % [카드 산술] → 관측 감소가 부피 배제 예측의 ≈80–100 배 — 섬유망과 SE 입자가 얽힌 꼴 (원문 *"netted by polymer fibers"* · *"PTFE network wrapped with SE particles"* — 피복 정량 없음) · 200 rpm 5 분 볼밀 (정본 세 편의 '적당한 밀링' ×0.69–0.75 와 같은 크기) · 측정 차를 원문이 가르지 않는다.
> · 우리 쪽 [카드 추론]: STEP3 는 PTFE 를 절연 상 (centerline) 으로만 찍는다 (CL-60) → 같은 부피 분율에서 이온 σ 는 ≈1.00 배가 예상된다 → '결과 전 대조 항목' 으로 등록할 수 있는 방향 · 크기 감각 (바인더가 SE–SE 목을 덮는 몫 · 피복 미표현) — 값을 맞추는 데 쓰지 않는다.
> · ⛔ 측정 꼬리표: 모든 σ 는 **360 MPa 로 누른 채** · 막은 탄소 코팅 Al 박을 500 MPa CIP 로 붙인 뒤 · 막 값만 **잰 1.49 Ω 에서 도선·접촉 1.04 Ω 를 뺀 0.45 Ω** (빼지 않으면 2.56 · ±0.1 Ω 이면 6.9–10.9 mS cm⁻¹ [카드 산술]) · PTFE 함량은 한 점 · 막 밀도 · 기공 · 입경 없음 · 다른 조성 (Cl 과잉) 이라 우리 σ₀ (Li₆PS₅Cl 펠릿 1.5 · 풀이기 3.0) 와 같은 표에 넣지 않는다.

> 2026-11-22 추가 — `hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode` [Hayakawa22] — **혼합 상태만으로 압분체 σ 쌍이 갈린다 (같은 조성 · 같은 360 MPa)**: LiNbO₃ 1 wt% 코팅 NCM523 (4.3 µm) : Li₆PS₅Cl (0.7 µm · 2.02 mS cm⁻¹) = 87.8 : 12.2 wt% (고체 중 SE ≈28.6 vol% [카드 산술 · ρ 4.72 다른 카드 · 1.64 랩 표준]) · 탄소 없음 · 이온 차단 셀 EIS 두 반원 → σ_e / σ_ion (10⁻⁵ S cm⁻¹ · ± SD N = 3) 고전단 믹서 3.94 / **4.25** · 막자 5.58 / **2.20** · 습식 5.15 / **1.76** [판독 그림 9 · 벡터] = σ_ion ×1.93 · ×2.42 · σ_e ×0.71 · ×0.76 · f_ion = σ_ion / σ_SE ≈ 0.021 · 0.011 · 0.009 [카드 산술] · 반쪽셀 Rs / Rct 71.0 / 13.0 · 105 / 21.0 · 101 / 49.0 Ω [인쇄 그림 12a 표] — 저자 해석 = 분산 ↑ → SE 경로 ↑ · AM–AM 접촉 ↓ · *"more uniform compressive force … coalescence between the SE particles"* (p.8 · 가설).
> · 우리 접촉망 대응 [카드 추론]: 압밀 DEM 의 초기 침대 (무작위 비중첩 삽입) 는 '고른 혼합' 하나라 막자 · 습식 쪽 상태 (SE 덩어리 · 분리) 를 원리적으로 못 낸다 → 혼합 이력을 등록하지 않은 σ 대조는 이 배수만큼 흔들릴 수 있다 · σ 의 방향 (분산 ↑ → σ_ion ↑ · σ_e ↓) 만 대조 표적.
> · ⛔ 두께 · 기공 · 맞춤 회로 · 측정 때 압력 미기재 · Rs 에 분리막 (인쇄 400–500 µm · SE 80 mg · Ø10 mm 면 겉보기 2.04–2.55 g/cm³ > 진밀도 1.64 [랩 표준] = 인쇄값끼리 안 맞음 [카드 산술]) 포함 · Rs 순서 (막자 105 > 습식 101) ↔ σ_ion 순서 (막자 > 습식) 어긋남 · 셀 하나 · NCM523 + LiNbO₃ (우리 NCM811 아님) → 절대값 전이 0.

> 2026-11-23 추가 — `zhang2026_mixing_sequence_shear_speed_ptfe_fibrillation_dry_graphite_anode` [Zhang26Mix] (X. Zhang · D. Li · C. Shen · K. Shen · X. Han · Y. Zheng, *Mater. Today Energy* Journal Pre-proof 2026 · MTENER 102458 · DOI 10.1016/j.mtener.2026.102458 · 실험 · 계산 없음 · 액체 LIB 건식 PTFE 흑연 음극 · 고체전해질 없음) — **같은 조성 (인조 흑연 : Super P : PTFE = 95 : 3 : 2) 에서 PTFE 투입 순서 · 고속 rpm 만으로 σ_e 가 갈린다**: 4 탐침 막 저항률 OSM-10000 **3.46** ↔ TSM-15000 **15.96 Ω·cm** (4.6 배 · σ 0.289 ↔ 0.063 S/cm [카드 산술]) [인쇄 p.18–19] · 분말 저항률 (누른 채 · 점마다 15 s) 5 MPa ≈24 ↔ ≈165 Ω·cm (6.8 배) → 20 MPa ≈6 ↔ ≈24 (4.1 배) [판독 그림 5a] — 저자 해석 = PTFE 를 흑연 + SP 와 함께 넣으면 섬유가 SP 를 흑연 사이에 묶고, PTFE 를 나중에 넣으면 PTFE–SP 덩어리가 SP 의 도전 역할을 없앤다 (*"we infer"* p.21).
> · 우리 접촉망 · STEP3 대응 [카드 추론]: [Hayakawa22] 와 같은 결론 (혼합 상태만으로 σ 가 배수로 갈림) 을 **PTFE 배치** 축에서 한 번 더 — 우리 STEP3 PTFE = 중심선 한 셀 절연 (CL-60 · wt% 만의 함수) · 압밀 DEM 초기 침대 = '고른 혼합' 하나 → 혼합 이력 · PTFE 배치를 등록하지 않은 σ_e 대조는 이 배수만큼 흔들릴 수 있다 · `lee2025_corolling_dryprocess_lpscl_ptfe` 의 조성 손잡이 (PTFE 0.5 → 5 wt% σ_e 34 → 0.011 mS/cm) 와는 다른 손잡이 (카드 §7-3).
> · ⛔ 흑연 음극은 흑연망이 전도 (NCM 양극과 자릿수 다름) · 막 두께 보정 · 시료 상태 · 분말 밀도 미인쇄 · 시료 하나씩 · SI 표 S2 의 TSM-10000 ↔ TSM-15000 행 이름이 본문 · 그림 5b 와 뒤바뀜 (본문이 맞음 [판독 검산]) · Journal Pre-proof.

> 2026-11-22 추가 — `bielefeld2022_li_kinetics_morphology_voids_fem_composite_cathode` [Bielefeld22] (A. Bielefeld · D. A. Weber · R. Rueß · V. Glavas · J. Janek, J. Electrochem. Soc. 169 (2022) 020539 · 3D FEM 전기화학 · COMSOL 5.4 · 역학 · 압력 없음 · 값 전이 0) — **복합 양극 SE 를 '남은 부피를 채우는 이상 접촉 연속체 (펠릿 σ 0.7 mS cm⁻¹)' 로 둔 전기화학 모델 = 우리 STEP3 와 같은 CONTACT_FREE 부류**: SE 입자 · 입계 · 협착 · 기공 없음 (실물 공극 14 % 자리를 SE 로 채움 → 모델 SE 58 vol% [카드 산술]) · CAM 42 vol% 구 (GeoDict 자리 표시 40 % · 겹침 ≤ 3 % · 고립 입자 손 이동) · 같은 재료 측정 입력 (Rueß 2020 GITT · EIS) 만으로 맞춤 0 · 0.02–0.5 C 충전 곡선 재현 (끝 용량 sim ≈190 · 166 · 106 ↔ exp ≈195 · 173 · 114 mAh g⁻¹ [판독])
> · 곡선 모양을 정하는 것은 미세구조가 아니라 SOC 의존 D̃_Li (7.5 × 10⁻¹⁸ – 6.9 × 10⁻¹⁶ m² s⁻¹ [판독]) · j₀ (0.017–0.155 A m⁻² [판독]) — 상수 입력은 첫 전압 상승을 못 낸다 · D̃ 측정 산포가 *"potential Achilles heel"* · j₀ 맞춤 관행을 다시 생각하라 (p.10) → 우리 STEP4 다결정 D 기본값 3 × 10⁻¹⁴ m² s⁻¹ (측정 아님 [우리 · CLAUDE.md]) 는 이 곡선 최대의 ≈44 배 [카드 산술] = STEP4 결과 전 대조 표적 (값 맞춤 금지).
> · ⛔ σ_eff 숫자는 내지 않는다 (전압 곡선뿐) · T 273.15 K 인쇄 · 입력의 원 측정 = Rueß 2020 (이 논문은 2 차 출처) · kim2024 카드가 이 논문에 귀속한 'i₀,ref 0.05 A/m²' 는 원문에 없다 (j₀ = SOC 곡선 · 상수 0.155 · 0.090 A m⁻²).

> 2026-12-01 추가 — `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` [Koerver17] (R. Koerver · I. Aygün · T. Leichtweiß · C. Dietrich · W. Zhang · J.O. Binder · P. Hartmann · W.G. Zeier · J. Janek, *Chem. Mater.* 29 (2017) 5574–5582 · 실험 · 전류 중단 in situ EIS + 해체 뒤 XPS · SEM · 계산 없음 · C 절 [Koerver18] 의 앞 논문) — **첫 충전에 양극 쪽에 남는 저항 증가와 그 원인을 가르는 대조 방법**: NCM-811 / β-Li₃PS₄ 70 : 30 wt (47 : 53 vol · 무탄소) · 조립 ≈445 MPa → 운전 64 MPa (방법 절에는 ≈70 MPa) · Li–In 셀 첫 충전에서 양극 계면항 ≈ +140 Ω (가장 가파른 곳 3.2–3.4 V vs Li–In) 이 다음 방전에도 대부분 남고 LTO 음극으로 바꿔도 초기 증가가 남는다 [인쇄 p.4–5 · 그림 2–4] · 첫 충 · 방전 176 / 124 mAh g⁻¹ (효율 70.5 %) [인쇄] · 두 원인이 같은 시점에 함께 보인다 — XPS: 충전 뒤 산화 S · P (가압 무통전 175 h 혼합물에는 없음) · SEM: 첫 충전 뒤 NCM 이차 입자 둘레 틈 + SE 쪽 음각 (50 회 방전 뒤에도) [인쇄 p.5–7 · 그림 5–6].
> · 우리 쪽 [카드 추론]: 이 논문도 ≈140 Ω 을 화학 (계면상) 몫과 기하 (접촉 상실) 몫으로 나눠 배정하지 못했다 (몇 Ω 씩 [미확인]) → 우리 접촉망 (Holm 협착 간선 · 위 [Greenwood66] 줄) 에서 사이클 뒤 접촉 면적 감소만으로 '저항 증가 전부' 를 환산하는 문장을 쓰지 않는다 · 결과 전 대조 항목은 방향과 위치 (양극 쪽 · 첫 충전 · 남는다) 와 형상 흔적 (둘레 틈) 의 정성 · 기하 몫의 입력은 [Koerver18] 수축 (부분 몰 부피) 과 우리 `--dv-pct` (F 절 2026-11-12 줄).
> · ⛔ 넘지 말 것: β-Li₃PS₄ (LPSCl 아님) · 무탄소 · Li–In · 한 조성 · EIS 는 누른 채 · XPS · SEM 은 해체 뒤 (같은 입자의 operando 면적 · 변형률 · 전류 아님) · 실접촉 면적 · 수축률 수치 없음 · EIS 증가분의 IR ≈25 mV ↔ 정전류 과전압 증가 ≈100 mV 가 서로 다르다 · '전기 접촉' = Li⁺ 교환이 되는 전기화학 접촉 (CAM–CAM 전자 경로 단절의 실측 아님).

> 2026-12-08 추가 — `patra2026_imaging_segmentation_reconstruction_transport_review` [Patra26] — **영상 복셀 수송 = 접촉 저항 없는 가지 (CONTACT_FREE)**
> · 원문 [§5.3–5.4 · §6 · Table 6]: 분할 영상 위 Fick · Nernst–Planck · LBM (bounce-back) · 기공망 · TauFactor · PuMA 로 유효 확산 · tortuosity factor — 입자 간 접촉 · 계면 저항 항은 리뷰 어디에도 없다 (ASSB 수치도 없음).
> · 우리 쪽: STEP3 복셀 FV 와 같은 가지 (면 조화평균 · 계면 항 0 · CL-81) · DEM 접촉망 (Kirchhoff · Holm 1/(2σa)) 은 그 몫을 낸다 — ps45 Hertz 망에서 수송 tortuosity 의 73–75 % 가 SE–SE 접촉 협착 (메인 리포 CLAUDE.md 10-13) ⇒ ASSB 문헌의 영상 기반 tortuosity factor 는 우리 tau2 의 하한 (σ 의 상한) 쪽으로 읽는다 · '실측 기하 + 접촉 법칙' 결합이 문헌 공백.
> · ⛔ 정의 · 가지 대응이지 값 대조가 아니다.

> 2026-12-18 추가 — `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` [Yun26Thick] (J. Yun · J. Kang · T. Yoon · Y. Lee · S. Y. Yang · J.-W. Lee, *EcoEnergy* 2026, 00, e70201 · DOI 10.1002/ece2.70201 · **우리 랩** · 실험 + 1D Newman–Tobias δ + 3D 입자 분해 연속체 전기화학 모델 · DEM · DFT 0 · 값 전이 0) — **두께 방향 이온 수송을 δ 로 옮기는 다리**: δ = L|j|(αn_eF/RT)(1/σ_e,eff + 1/σ_ion,eff) (식 1 · SI Note 1) · 점검값 0.972 · 8.744 · 24.288 (40 · 120 · 200 µm · 1C = 1.92 · 5.76 · 9.60 mA cm⁻² [인쇄 SI p.9]) · α n_e = 0.5 로 재현 (원문 미기재 [카드 산술]) · 입력 σ_ion,eff 0.25 · σ_e,eff 0.40 mS cm⁻¹ 은 이 논문 측정이 아니라 [Schlautmann23] 값
> · 우리 쪽 [카드 추론]: 우리 압밀 구조 σ_ion,eff (접촉망 · 복셀 FV) 결과를 같은 식에 넣으면 '몇 µm · 몇 mA cm⁻² 까지 반응이 고른가' 로 말할 수 있다 — α n_e 와 σ_e 를 같이 밝혀야 한다 (이 논문 σ_e 입력이 δ 0.40 · 3D 모델 100 · DC 분극 측정 3.02 mS cm⁻¹ 로 셋이고, 3.02 를 넣으면 δ(200 µm) 24.3 → 16.2 [카드 산술]).
> · 3D 모델 = 4 µm 강체 구 (80 면 icosphere) 무작위 쌓기 + 사이 SE 연속 채움 (표 S2 · 20 × 20 × 40 / 200 µm) → 우리 STEP3 와 같은 CONTACT_FREE 부류 (CL-81) · 압밀 · 접촉 협착 · 변형 없음 — 같은 모델에 DEM 압밀 구조를 넣는 비교가 접촉 · 압밀 몫을 가르는 시험이 된다.
> · ⛔ 입력 아님: 400 MPa 복합층 · 100 MPa 분리막 · 150 MPa 운전 (누른 채) · 진밀도 SE 1.64 (랩 표준과 같음) · 기공률 18.6 % = 복합층 계산값 (순수 SE 10–13 % 와 다른 양) ↔ SEM 이진화 빈틈 4.0 → 2.8 % (LZC ≈17 nm 코팅 · 정의가 달라 6 배 차) · AFM 탄성률 LZC 20.1 · LPSC1.6 17.2 GPa (국소 압흔값 · 우리 E_eff 와 다른 양) · '코팅이 압착 때 요철을 받아 접촉을 넓힌다' (p.7) 는 시험 안 된 주장 · 셀 하나씩.

> 2026-12-18 추가 — `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` [Schu26CIP] (L. Schuster · J. Hubl (공동 1저자) · … · J. K. Eckhardt · J. Janek, ChemRxiv 2026-12-10 · DOI 10.26434/chemrxiv.15013741/v1 · 프리프린트 · 동료 심사 전 · SI 미업로드) — **σ_eff(ρ) 펠릿 5 점 · 실패 기전 · 2D RC 망 시뮬 (CONTACT_FREE 와 같은 부류)**
> · 원문 [`Fig 3b` 판독 · 끝점 인쇄 p.10]: σ_eff 1.31 · 1.92 · 2.25 · 3.39 · 3.80 mS/cm (ρ_rel 73.5 → 85.1 %) · 전극–SE 지름 비 수축 보정 · 원문 p.9: 접촉 ↑ → 전도 참여 부피 ↑ · *"intrinsic bulk and grain boundary resistivity should not be affected by densification"*.
> · 원문 [p.13–15 · p.34]: 2D 복셀 RC 망 (SEM 50 × 37.5 µm · 24.42 nm · LPSCl σ 3.0 mS/cm · ε 50 ε₀ · 기공 ε₀ · 접촉 저항 항 없음) → 130 ↔ 400 MPa 임피던스 'twofold' · 절대값 불일치 (3D 자유도 · 패시베이션 · 미세 기공).
> · 카드 산술: σ = 0.2206·ρ_rel − 14.98 (R² 0.974 · 절편 ρ ≈67.9 %) · 시뮬 비 1.93 ↔ 실험 σ 비 2.90 (2D 가 변화 폭 ≈2/3) · 시뮬 입력 σ 3.0 < 같은 논문 실측 σ_eff 3.8 (CIP) · ≈4.45 (WIP 판독).
> · 원문 [p.16–17 · Fig 5 판독]: CCD ≈1.75 · 1.5 · 1.5 · 2.0 · 3.0 mA/cm² (셀 하나씩) · 저밀도 = 연결 기공 따라 점진 침투 · 고밀도 = 파괴 hard short · 전이 ≈80 % (저자) · PIB 시트는 0.25–0.5 mA/cm² 에서 모두 실패.
> · 우리 쪽: 단계 7 결과 전 대조 곡선 후보 (σ(ρ) · '등방 · 뺀 뒤 · 기하 · 1.87' 표지) · STEP3 CONTACT_FREE (CL-81) ↔ 접촉망 (Holm) 비교와 같은 질문 — 남는 ≈1/3 이 3D 자유도인지 접촉 저항인지 이 논문은 가르지 않는다 · σ_grain 3.0 (CL-91) 를 압력 무관 상수로 두는 관례 쪽 정성 근거.
> · ⛔ 시뮬 매개변수 (σ 3.0 · ε 50 ε₀) 를 우리 입력으로 옮기지 않는다 · CCD 셀 하나 · 전이 압력 200 / 250 / 300 MPa 세 표현 · 굴곡도 숫자 없음.

> 2026-12-18 추가 — `li2026_ml_graph_microstructure_tpb_concurrent_channels_ssb_cathode_txm` [Li26Graph] (Z. Li · S. Deng · Y. Liu · J.-M. Hu, ACS Energy Lett. 2026, 11, 4334–4342 · DOI 10.1021/acsenergylett.5c04258 · SDCP 원고 ¶63 참고 [43]) — **TXM 2D 조각 → 입자 그래프 · AM 마다 종류별 이웃 수 · AM–SE–C 삼각형 (TPB) · 동시 Li⁺/e⁻ 통로 · 가중 차수 — 지표 정의만 (값 전이 0)**
> · 원문 [SI p.3–4]: 7×7 팽창 (최대 3 화소 · 화소 20 nm → ≈60 nm [카드 산술]) 겹침 = 이웃 · *"near-boundary contact rather than true geometric overlap"* · NMC 마다 NMC · SSE · 흑연 이웃 수를 센다 · 간선 가중치 = 겹친 화소 수의 축척판 (축척 [미확인]).
> · 원문 [p.4337–4338 · 표 S1–S3]: NMC811 : LPSCl : 흑연 6 : 4 : 2 질량 · 867 MPa 성형 · 셀 9 MPa · ex situ · 떼어 낸 덩어리 · NMC 350 중 TPB 48 · 동시 통로 136 · 둘 다 Ni K-edge 분포 표준편차 · 봉우리 거리가 작다 · 분극의 TPB 효과는 동시 통로를 넣으면 사라짐 (p 0.17) · Pearson r 가장 센 것 = 가중 차수 ≈−0.60 [판독].
> · 우리 쪽: 단계 7 결과 전 대조 항목 후보 — 우리 3D 접촉 그래프에서 AM 마다 (AM · SE · CA) 부분 배위수 · AM–SE–CA 삼각형 수 · 동시 통로 여부 · 접촉 면적 가중 차수를 뽑는다 · 이웃 판정 폭 (겹침 > 0 ↔ 간극 δ) 은 우리 정의로 따로 적는다 (이 논문 60 nm · 원고 0.15 µm 는 서로 다른 값).
> · ⛔ 2D 단면 · 근접 포함 이웃 · 덩어리 8–12 물체 · 이완 상태 — 48/350 · 136/350 · r · p 를 우리 배위수 · 퍼콜레이션 검증에 쓰지 않는다 · 크기비 → TPB 밀도 문장은 ref 44 (lee2025) 의 결과.

## C. 역학 / morphology — MPM 고유 (문헌 DEM은 형상 못 바꿈)

> ⚠ **2026-09-27 한정** — 결합구 사슬이면 문헌 DEM 도 섬유의 **굽힘 · 재배향은 창발**한다 ([Sankar26], §F).  못 바꾸는 것은 입자의 **형상 (소성)** 이다 —
> 이 절 제목의 뜻은 그것.  우리 MPM 은 섬유 굽힘을 `--fibre-buckle` 로 **처방**한다 (동결 AM scaffold 가 섬유를 눌러 휘게 하지 못해서, `docs/fibre_rod_mpm_design.md` §RESULT).

> ⭐⭐ **2026-09-22 추가 — [Lee26-ESM] (우리 랩): 입자 *내부* 응력장이 균열 위치를 정한다 — 우리 A10 이 갖지 않은 절반.**
> (`papers/lee2026_microcrack_tolerant_bilayer_cathode_chemomech_fastcharging.md` §3·§7; ⚠ **액체계 LIB, NCM92 — 값 전이 금지, 형태·설계논리만**)
> - **체인 (전부 stated)**: 3C 충전 → 분리막 쪽 우선 탈리튬(액체 c_e 구배 + 이온 옴) → LPC(12 µm 다결정) 의 Δc = c_center − c_surface **1.5 (분리막 쪽) vs 0.2 mmol cm⁻³ (집전체 쪽)**
>   → 표면 von Mises **~300 vs ~60 MPa** → FIB-SEM 균열 면적분율 **3.4 vs 1.2 %**. SSC(3 µm 단결정) 는 무균열.
> - **우리 층위 지도에서의 자리**: 그들 = **입자 내부 연속 응력장(Δc 구동), 접촉·소성·파괴·층간 계면 없음(선형탄성·이상 계면)**; 우리 A10 = **접촉 박리(Bucci CZM)** 만, 입자 내부 응력 없음;
>   DEM Auerbach = 압밀 시 파괴. ⇒ 정확히 **상보** — "균열 위치(그들) + 접촉 손실(우리)" 를 합쳐야 R_ct(N) 이 닫힌다. STEP4 의 per-particle c(r) 로 Δc 프록시는 지금도 계산 가능(§G 축).
> - ★ **설계 결론이 조성이 아니라 배치**: 같은 SSC 함량의 단층(5:5) 은 무효, 2:8 은 악화, **SSC-only 10 µm 상층(BLE-10)** 만 LPC 표면응력 <150 MPa · 유지율 62.4 → 76.2 % · 균열 ~1 %.
>   SPC(소형 *다결정*) 상층은 실패 = 크기만으로 부족, **단결정성** 이 필요 (`jung2023_single_crystal_ncm_morphology`·`trevisanello2021` 의 ASSB SC-유리 방향과 일치).
> - ⚠ **ASSB 로 옮길 때 바뀌는 것**: (i) 분리막 쪽 집중의 원인 항 — 액체 농도분극(Fig 2e) vs 우리 SE 망 옴(STEP4 2C: 이온 84–90 mV 지배, 전자 0.01–0.03 mV);
>   (ii) 그들 D_s LPC 5×10⁻¹³ / SSC 1×10⁻¹⁴ m² s⁻¹(SSC 는 **가정**), i₀ 20 / 2 mA cm⁻²(SSC 는 **가정**) 는 액체 PC-빠름 밴드 — `docs/ncm_sc_poly_electrochem_anchors.md` §1 대로 ASSB 에선 역전, 이식 금지;
>   (iii) AM 300 MPa 옆의 SE 는 항복(σ_y 0.15–0.30 GPa)해 하중을 재분배 — 액체계엔 없는 완화 경로(정성).
> - ⛔ nanoindentation E_IT 5.17 / 6.02 GPa · H_IT 0.086 / 0.18 GPa(Fig S9, "cathodes") 는 **전극/입자 유효값** — 모델 E 191 GPa(NMC333 문헌값) 와 다른 양. E_AM 앵커로 쓰지 말 것;
>   SSC/LPC 경도비 ≈2.1 만 ASSUMED 파괴문턱 비 후보. (우리 E_AM 140 / NCA 175 / 이 논문 191 = 출처-방법 산포, 결론 무영향 — AM 강체.)


> ⭐⭐ **2026-09-11 추가 — [Xu23]: 이 축에 *제3 범주*가 생겼다.  "형상이 바뀌는 이산 입자계"**
> (`papers/xu2023_realistic_am_shape_cgmd_calendering.md` §4-B; ⚠ 액체계 LIB, NMC111 AM)
> 아래 목록은 *"문헌 DEM 3 편(Varkey·Bazzoun·Duquesnoy)이 전부 형상소성 없음 = frame[5] 3중 독립 확인"* 이다.
> [Xu23] 는 **그 목록의 반례가 아니지만 단순한 추가도 아니다** — **형상은 바뀌는데 소성은 아니다.**
>
> | | 입자 SHAPE 가 바뀌나 | 무엇이 바뀌어서 | 부피 | 하위 자유도 |
> |---|---|---|---|---|
> | **우리 DEM** (hooke/hysteresis) | ⛔ | — (δ 겹침은 기하 프록시) | ε_sphere 규약 보존 | 없음 |
> | Varkey26 · Bazzoun26 · Ngandjong21 · Duquesnoy23 | ⛔ | — | — | 없음 |
> | **★ Xu23** | ✅ **2차입자 수준** | **1차구의 재배열 + 겹침 증가** | ⚠ union 부피가 줄 수 있고 **후처리가 CGMD 부피로 되돌린다** | **Ø1.59 µm 1차구 평균 62 개/입자** |
> | **우리 MPM** (J2, ν 0.49) | ✅ **연속체 수준** | **부피보존 소성 유동** | 정의상 보존 | 격자 물질점 |
>
> ⛔ **분류 주의**: LAMMPS `fix rigid` **clump 이 아니고**, polyhedra 도 superquadric 도 아니다.
> 1차구는 **각자 독립 자유도**를 갖고 **JKR 점착**으로만 묶인다 — `γ_intra = 10⁶ pg µs⁻² ≈ **1000 J/m²**`(`derived(ours)`
> 환산; 실 NMC 표면에너지의 ~10³ 배 = **2차입자를 안 부서지게 붙드는 수치 구속**), `γ_inter = **0**`.
> ⇒ 변형의 세기를 정하는 것은 **항복응력이 아니라 그 수치 구속**이다.  **우리 MPM 을 대체하지 않는다.**
>
> ★★ **그 대신 우리에게 없는 관측량을 준다 — Krumbein 구형도 `(bc/a²)^⅓` 분포** (GeoDict 타원체 피팅, Fig 5).
> 두께를 **36–42 % 줄이는 동안 가우시안 피팅 모드가 96 % AM `0.782 → 0.736–0.750` · 94 % AM `0.804–0.822 → 0.760`**
> = **−0.04 ~ −0.06** 만 움직인다 (digitized; 본문 stated 는 *"peak is always around 0.7–0.8"* 뿐).
> ⚠ **폭 변화는 두 조성에서 부호가 반대**(96 % 넓어지고 94 % 좁아짐) ⇒ **폭은 인용 금지, 모드만.**
>
> ★★ **두 가지 함의**:
> ① **우리 AM-frozen scaffold 규약의 외부 지지** — AM 을 **변형 가능하게 풀어 놓은** 모델이
>    *"the secondary particles have suffered from **modest deformations** at high pressure due to the mechanical
>    properties of NMC111"* 라고 결론한다.  ⚠ 조건: 그들 AM 은 **E 135 GPa · 96 wt%** 이고 무른 상이 4–6 wt% 뿐이라
>    하중을 AM 골격이 진다; 우리는 SE 가 18–50 wt% 라 하중 경로가 다르다 ⇒ **정성 지지, 정량 전이 불가.**
> ② **즉시 흡수 대상** — 우리 MPM 은 **진짜 소성**을 하면서도 이 관측량을 **안 내고 있다**.
>    변형된 SE 상을 watershed 로 분리 → 타원체 피팅 → 구형도 분포.  **우리 쪽이 훨씬 크게 움직여야 정상**이고,
>    그 대비가 곧 **frame[4] 교차검증의 새 관측량**이다.  ⚠ 선결: 플래튼 정지 결함(SR track 2) — 구형도는 정지 프레임에 걸린다.
>
> ★ **배향은 음성 결과**: *"quite random and it is difficult to identify a clear variation pattern"* (Fig S6)
> ⇒ *"압연이 입자를 눕힌다"* 는 주장을 이 논문에서 인용하지 말 것.
>
> ⚠ **대가 하나** — 구를 쌓아 형상을 만들면 **입자 *내부*에 인공 공극**이 생기고 그것이 τ 를 오염시킨다(SI 명시).
> 이 논문은 **형태학적 팽창–침식 후처리**로 지우는데, **그 인자가 τ 검증 표적에 맞춰 선택됐다**(§B 블록).
> ⇒ *"형상 모델은 **표현 규약**을 런 전에 등록해야 한다"* 는 우리 규율의 **외부 실패 사례**.

- 문헌: Varkey "elasto-plastic"은 **CONTACT 힘법칙만**(Thornton–Ning), 입자는 완벽 구 — "구=타협,
  현실 형상=향후 과제" 명시. Bazzoun도 구만.  **★ Duquesnoy 2023(ARTISTIC 캘린더링 DEM)도 rigid-구형**(CBD-shrink 건조=
  부피연산, 형상소성 없음) → **제조시뮬 최전선 3편(Varkey·Bazzoun·Duquesnoy)이 모두 형상소성 없음 = frame[5] *3중* 독립확증**
  (우리 MPM 이 메우는 형상-morphology 절반이 세 논문 다 빠짐).
- 우리: MPM 진짜 소성 형상변화(SEM 일치), void-fill flow, Σdg 변형장.
- 왜: 강체 구 DEM·단상 연속체는 granular 재배열을 못 잡아 둘 다 연화 럼핑 필요 (frame [1]/[2]).
- 인사이트: **morphology·소성 floor(<20 %)·변형장 = 우리 MPM이 메우는 간극** (Varkey가 스스로 인정 = frame[5] 확증).
- ★★ **frame[5] 4중 확증 — 그것도 *우리 접촉법칙의 저자 본인*이** (2026-08-25, `papers/giannis2021_stress_based_multicontact_dem.md` §1):
  **S. Luding 이 공저**한 Giannis 2021 이 서론에서 MPFEM·FEM-DEM·**MPM**·BPM 을 *"단일 입자의 **이방성 변형**과
  **변형 후 임의 형상**을 다룰 수 있는 방법 — 그러나 **높은 계산비용이 많은 입자 수에서의 사용을 막는다**"* 로 정리하고,
  그래서 **DEM + 접촉법칙 보정** 쪽을 택한다고 명시한다. ⇒ **"형상은 MPM, 규모는 DEM"** 이라는 우리 분업이
  *우리 hooke/hysteresis 정의서를 쓴 사람 자신*의 문장으로 외부 확증된다. 우리 scaffold 커플링(DEM 골격 + SE 만 MPM)은
  그가 지적한 **비용 장벽을 우회하는 형태**이므로, 이 문장은 우리 방법 선택의 정당화로도 그대로 쓸 수 있다.
  ⚠ 단 Giannis 2021 자신은 **소성이 아예 없다**(기반 = 순수 Hertz) — 형상은커녕 **접촉 소성도 없다**. 층위 ① 탄성 non-binary.

- **★★★ 2026-08-25 정정 — 층위 지도에 새 칸 "층(2.75)" 이 생겼다 (Zunker & Kamrin 2024 I·II / 2025)**
  (digest 3장 = `papers/zunker2024_mdr_contact_model_partI.md` 외 2).  **위 "문헌 DEM 은 형상 못 바꿈" 은
  *자유형상* 에 대해서만 참이다.**
  | 층 | 정의 | Varkey · Bazzoun · Duquesnoy · So | **Zunker 2024 I+II / 2025** | 우리 DEM | 우리 MPM |
  |---|---|:--:|:--:|:--:|:--:|
  | (1) 접촉 힘-변위 LAW | 항복 → 소성분기 + 잔류겹침 | ✅ (Varkey·So) | ✅ **δ-의존 경화곡선** | ✗ | ✅ J2 |
  | (2) 접촉 AREA 소성 | 소성 접촉면적 | △ / ✅(So) | ✅ 비압축 반영 해석식 | ✅ Stage-E(사후) | — |
  | (2.5) 다중이웃 결합 | 이웃 접촉이 이 접촉을 바꿈 | ✅ **평균장** F_mc(Varkey) | ✅ **기하·부피보존**(평균장 아님) | ✗ | ✅ exact |
  | **★(2.75) 매개변수 형상 상태** | 형상이 상태변수로 살아 **힘·신규접촉·공극소멸 판정**에 되먹임 | ✗ | ✅✅ **R 성장 + 잘린 구관** | ✗ | (상위) |
  | (3) **자유형상** SHAPE 소성 | 임의 형상·내부 유동·변형장 | ✗ | **✗** | ✗ | ✅ **진짜** |
  - **무엇이 실제로 변하나**: 입자당 **겉보기반경 R**(스칼라 1개) + 접촉당 **δ_max** → `R 의 구 − 접촉마다
    잘린 구관`.  **사후 역산이 아니다** — 그 상태가 (i) 기존 접촉의 힘을 올리고 (ii) **상대변위 0 인 2차
    접촉을 새로 만들고** (iii) `A_free/A_tot` 로 **벌크탄성(공극소멸)을 발동**시킨다.  변형형상을 **재구성해
    FEM 과 대조**까지 한다 (2025 §5, 접촉패치 5개 일치).
    ▶ 2026-11-12 출판본 (§5.2 · 부록 E): *"접촉패치 5개"* 문장은 없고, Particle 1 의 FEM 접촉 **9 개 중 13 번을 놓친다**
    (전단이 만드는 비등방 변형 · *"classical DEM more generally"*) · 저자는 *"predominately isotropic loading"* 에 쓰라고
    한다 (각주 2) — 아래 '여전히 못 하는 것' (이방 · 비축대칭) 을 원문이 확인.  접촉 면적 합은 FEM 의 74 % [판독].
  - **여전히 못 하는 것 = 우리 MPM 이 지키는 영역**: **이방 배럴링 · 비축대칭 유동 · 재료 국소이동(void-fill
    의 흐름 자체) · 오목 프로파일**(모델은 항상 볼록, 실제는 δ_o,max/R_o>0.15 에서 오목-볼록) **· 파쇄 ·
    내부 응력/변형장**.  고구속에서는 구관 교차로 R 성장이 **붕괴**해 아예 **동결**시킨다 (Part II §4.3.3).
  - ⇒ **정본 문장 정정**: ~~"층(3) 입자 형상 소성은 23년째 아무도 못 함"~~ →
    **"층(3) *자유형상* 소성은 DEM 에서 여전히 아무도 못 한다.  그러나 층(2.75) — 형상을 매개변수 상태변수로
    들고 물리에 되먹이는 것 — 은 2024 에 열렸다."**
    `our_dem_baseline.md` §3 의 *"진짜 소성 입자 형상변화"* 도 **"*자유형상* 소성 · 내부 변형장 · 비축대칭
    유동 · 재료이동 기반 void-fill"** 으로 **좁혀 다시 쓸 것.**
  - ★ **부수 성과 (우리에게 유리)**: 그들 부피부기 `ΔV = −ΔV_e`(소성 등적) + `V_geo = (4/3)πR³ − Σ(π/3)δ²(3R−δ)`
    는 **우리 `ε_sphere`(= ΣV_o) 와 tr(ε̄) ≈ 1 % 이내로 같은 양**이다 ⇒ **ε_sphere 규약이 외부 역학으로 지지된다**
    (`ε_union` 은 잘린 부피를 되돌리지 않아 고체 과소계상 = 우리가 "상한/sanity 용"으로 강등한 것과 정합).
    ⚠ 공통 실패도 같다 — 구관이 심하게 교차하면 둘 다 무효(그들 ΔR 음수 ↔ 우리 ε_sphere 음수).
  - ★ **Varkey `F_mc` ↔ Zunker `F_Bulk` = 같은 증상 다른 처방** (상세 = 카드 ② §7-2):
    Varkey 는 **평균장 1항(β=0.5)** 으로 럼핑 + **상시 연속**; Zunker 는 **2기구로 분해**(R 성장 = 기하
    다중이웃 / 벌크 = 공극소멸) + **문턱 스위치 `A_free/A_tot < ψ_b`**.  필요물성 Varkey ν vs
    **Zunker κ (= 우리 DFT B₀ 26.23 을 그대로 사용 가능)**.
- **Martin–Bouvard 2003** 2-메커니즘 분해: 경상 force-network(K_h≈1.3@20→1.8@40 vol%, N₂₂/N₁₁→3.5) = 우리
  AM load-shielding / 연상 excluded-volume 과변형(+20–40%) = 우리 MPM void-fill → **복합 porosity 관계식 두 항**.
- **So 2021** Fig5–6: Si AM-AM 응력집중(2.5→5.9 GPa, overlap 0.007)·SE-SE는 H_SE 캡 = 우리 real_14 AM-shielding
  (SE overlap 1.75%)을 다른 소재로 독립 재현.
- **★ Lee 2025 (실험) — 우리 MPM/CBD/파괴 모델의 실험 검증 (frame[4])**:
  - **binder-VGCF fibril 망 SEM** (Fig 3h,i + Supp Fig 17/18): 계면을 가로지르는 **꼬불꼬불(squiggle) 곡선 섬유망**이
    VGCF를 그물치고 SSE-전극을 잇는 것을 *실측* + 5단계 fibrillation 모식(접촉→shear 이동→stretched&fibrillated→
    새 접촉→반복).  → ★ **우리 PTFE CBD 모델의 실험 검증** (`docs/cbd_morphology_roadmap.md` batch1: **curl(worm-like) +
    nucleate-on-carbon + shear-draw d∝√(V/L)**) — 우리 시드 모델이 *literature/실험-grounded*임을 직접 인용 가능.
    단 그들은 *막 제조 shear* 공정 — 우리 RVE는 그 공정을 재현 안 함(개념 검증으로만 사용).
  - **PC-NCM 균열 / SC-NCM 무손상** (Fig 2b,c + Supp Fig 6–8, 300→500 MPa서 PC 균열↑·debris): → ★ **우리 DEM
    AM_P(다결정) 파괴(92:8 8mAh서 37–40%)·AM_S rigid 가정의 실험 라이선스** (Auerbach/fracture-Holm 검증점).
    PC는 *진짜로 깨지고* PTFE는 *진짜로 소성 draw* → rigid-sphere 한계를 우리 MPM(형상)·fracture(균열)가 메우는 게 옳다는 실험 근거.
  - **바인더 연화 DMA 67%↓**(30→120 °C, Supp Fig 10) = 우리 E_eff 18× 연화의 *바인더 측* 물리(온도↑→σ_y↓→압밀↑, Bouvard2000과 결 같음).
  - 우리 우위(그들 없음): 정량 porosity·Heckel·coordination·coverage% · MPM 정량 변형장 Σdg·void-fill flow ·
    명시적 접촉망 σ 삼중항.  그들 void는 *사이클 후 계면 void 상대비*(ImageJ)지 압밀 porosity 아님 → 우리 15.6%와 직접 비교 금지.

- **★ Kang(Jihyeon) 2025 (Adv. Mater. 2416872, 중앙대+현대차, LIB 건식전극 — ⚠랩 Junhee Kang 아님) — "bollard hitch"
  앵커 바인더 = 우리 SDCP 화학앵커의 개념-클래스 독립 선례** (digest `papers/kang2025_bollard_anchored_binder_dry_electrode.md`,
  CSV `docs/data/kang2025_bollard_binder_anchors.csv`):
  - **앵커링 물리 (그들)**: PC(PAA-grafted **sodium** CMC)가 NMC 산화물 표면에 **Na⁺-매개 화학흡착** — E_ads
    **PC_2Na −2.24 ≫ PC_1Na −1.12 ≫ 극성쌍극자 −0.37 ≫ PTFE_dimer vdW −0.09 eV**; PTFE fibril은 bollard의 자유 Na에
    **Na–F −0.35 eV**(PTFE-NMC의 2–4.5×) + PAA 가지 물리얽힘으로 계류.  400 K NVT-MD 10 ps: PTFE-only 들뜸
    (표면거리 4.2→6.6 Å, **그림 디지타이즈로는 `figure-read` 4.75→6.60**) vs PC 동반 계류(4.53–5.04 Å).
  - 🔴 **2026-08-29 SI 전수 재digest에서 뒤집힌 것 4가지** (초판은 본문만 봤다):
    ① **"MLP-DFT" 는 DFT가 아니다** — SI p.7 원문 = **PFP v3.0.0 (Matlantis 범용 NNP)**.  논문의 "deep-learning
    based DFT" 는 명명 오류.  ⇒ **우리 uma-s-1p1 과 정확히 같은 층위**이므로 "그들 DFT vs 우리 MLIP" 프레이밍은
    폐기.  (진짜 DFT는 Gaussian16 B3LYP/6-31++G(d,2p) 로 **IR 진동수만**, scale 0.945 — 계산 1710/1527/1043 vs
    실험 1710/1590/1021 로 C=O만 정확.)
    ② **−2.24/−1.12/−0.37 eV 는 "상태의 흡착에너지"가 아니라 사후분류 class의 표본평균이다.**  Fig S15 실물
    판독 = **15개 회전배열 → 완화 후 표면접촉 Na 수로 사후 3분류 → class 평균**, class 크기 **8 / 3 / 4**(=15,
    본문 "15" 가 맞고 SI 캡션 "14" 가 오기).  개별값: 2Na −2.33…−2.16(평균 재계산 **−2.251**) · 1Na −1.14/−1.12/
    −1.10(스프레드 0.04, 사실상 1점) · 0Na **−0.71/−0.34/−0.29/−0.12**(스프레드 0.59 > class 평균 0.37 ⇒ 이
    class 평균은 무의미).  PTFE_dimer 는 개별 배열이 SI에 없어 **n 미상**.  ⇒ 우리 규율 언어로 **집계 규칙을
    결과를 보고 정한 것** — 사다리 *방향*은 견고하나 **숫자를 estimand로 이식 ⛔**.
    ③ **porosity 중의성 해소** — Table S3 정본: **25.90 / 19.47 / 17.68 %**(절대).  단 `ε = 1 − ρ_el·Σ(w_i/ρ_i)`
    로 **가정한 tap density**(NMC 4.86 / SuperP 1.60 / PC_PTFE73 **1.17** / PTFE **0.52** / PVdF **0.45**)에서
    계산한 값이고, 세 전극의 밀도·조성이 같으므로 **차이는 binder tap density 하나가 전부 만든다**.  명시 입력으로
    재계산하면 일률 **+2.2 %p** 어긋난다(차이는 정확히 재현) ⇒ **순위·격차만 인용, 절대값 ⛔**.  XRM은 카본·바인더가
    X선 투명이라 porosity 산출에 쓰이지 않았다.
    ④ **Fig 4c y축 라벨 `kJ mol⁻¹` 은 오기 — 실제 eV** (Fig S15 개별 라벨이 전부 eV; kJ/mol이면 −2.24 kJ/mol =
    −0.023 eV 로 저자 자신의 PTFE vdW −0.09 eV 보다 약해져 논지 자기모순).
  - ⚠ **XPS Na–F 는 결정적 증거가 아니다**(저자의 유일한 실험 기둥): F1s 신규 **691.99 eV**·Na1s 신규 **1073.5 eV**
    를 Na–F로 배정하나 (i) 이온성 NaF F1s는 **≈684–685 eV로 C–F(689)보다 낮아야** 하는데 **더 높은** 쪽에 배정했고
    저자 근거("F 주변 전자밀도 감소")가 Na⁺···F⁻ 물리와 반대, (ii) F1s 신규성분 **+2.77 eV**·Na1s 신규성분 **+3.0 eV**
    로 **두 원소가 같은 양 밀렸다** = 절연 폴리머 2상의 **차등대전** 신호에 더 잘 맞는다(대전보정·flood gun 언급 0),
    (iii) PC70:PTFE30 에서 F는 Na의 **≥6배** 몰인데 F1s 면적 다수가 Na–F로 배정.  ⇒ 인용 시 **"저자 해석"**임을
    명시하고 우리 주장의 하중을 걸지 않는다.
  - ★ **우리 SDCP와 판정 — 같은 개념-클래스, 4가지 차이**: 둘 다 "CAM 산화물 표면 *이온성* 화학흡착이 PTFE
    vdW-only 접착을 대체"; 이온성≫극성≫vdW 사다리 = 우리 **doped(−4.797) ≫ neutral(−3.02 eV)** 방향의 분자스케일
    외부 확인(frame[4]-형).  차이: (i) 그들 **양이온 Na⁺ 표면 브리지** vs 우리 **음이온 −SO₃⁻ Li-O층 삽입**(O–Li
    1.83 Å×2); (ii) 그들 **이중-바인더**(절연 bollard + PTFE rope 0.6 wt% 유지) vs 우리 **단일 도전바인더**(SDCP가
    앵커+전자전도 겸업, PTFE-free 지향); (iii) 그들 σ_e 1.30 S/cm 최고는 **분산/3D망 효과**(PC 절연) — 우리 SDCP
    전도축과 다른 채널(=A5 dispersion 증거); (iv) 역학 매핑은 우리가 앞섬(footprint→γ 0.93 J/m²→coh) vs 그들
    fragment E_ads에서 종료.  ⚠ 절대 E 비교 금지(fragment·facet·코드 다름) — 서열만.
  - ★★ **우리 SDCP에 직접 쓰이는 한 조각 — 음이온기(−COO⁻/−SO₃⁻)를 중성계로 다루는 레시피와 그 함정**
    (2026-08-29 SI 판독 소득; digest §4.5):
    - **왜 Na가 있나 — 둘 다다.** (i) *실재*: 원료가 **Sodium carboxymethyl cellulose**(Samchun C0292; 초록도
      "PAA-grafted **sodium** CMC"), FTIR이 카복실산 C=O 1710이 아니라 **carboxylate COO⁻ 1590**으로 배정,
      Na1s **1070.5 eV = Na–COO⁻** 검출, EDS에서 Na를 **PC의 마커**로 사용.  (ii) *계산상 역할*: −COO⁻ 2개 +
      **Na⁺ 2개 = 총전하 0의 닫힌 껍질 중성 fragment** ⇒ 배경전하·대전슬랩 보정을 전부 회피.  NNP는 대전계를
      못 다루므로 **필수 선택**이었다.
    - **라벨 2Na/1Na/0Na 는 조성이 아니다** — **15배열 전부 Na 2개**(Fig S15 실물 확인; PC_0Na 배열에도 Na 2개가
      표면에 안 닿은 채 존재).  본문의 *"the **free Na site** in the PC_1Na system"* 이 이를 확정.  즉 라벨은
      **완화 후 표면에 접촉한 Na 수**다.
    - **결합 모티프 = `–COO⁻ ··· Na⁺ ··· O²⁻(surface)` 양이온 브리지** — 각 Na⁺가 위로 카복실레이트 O 2개
      (4원환 킬레이트), 아래로 표면 O 2개에 배위.  **유기 음이온기가 산화물에 직접 붙는 게 아니다.**
    - 🔴 **함정 ①(estimand 이동)**: 짝이온을 넣는 순간 **그 짝이온이 결합 자리가 된다.**  그들 −2.24 eV는
      "−COO⁻ 가 NMC에 붙는 에너지"가 **아니라** "Na⁺ 2개가 표면 O에 붙는 에너지"다.  우리가 −SO₃⁻ + Li⁺ 로
      중성화하면 재는 것이 술폰산–표면 결합이 아니라 **Li⁺ 브리지**일 수 있다.
    - 🔴 **함정 ②(상태선택이 곧 프로토콜)**: 짝이온 **초기 배치**가 상태 분포를 정한다.  그들은 15회전으로
      우연히 3상태를 얻고 사후에 묶었다.
    - ⇒ **우리 대응**: `kb/templates/estimand_card.md` §1–3 에 **"짝이온 종·개수·초기배치 정책"과 "무엇을 X로
      정의하는가"를 먼저** 적고, 가능하면 **짝이온-중성화 경로 / 대전계+보정 경로 둘 다** 계산해 차이를 보고한다.
      ⛔ "결과 보고 3분류 → class 평균" 은 우리 규율 위반(→ `db/governance/decisions.json` 등록 대상).
  - **PTFE `n = 48` 장쇄의 용처 확정**: 흡착에너지(Fig 4c)는 **PTFE _dimer_**, MD(Fig 4d–f·S16)는 **장쇄 n=48**.
    ⇒ **−0.09 eV를 MD 장쇄의 결합력으로 읽으면 안 된다**(장쇄 E_ads는 아예 계산 안 됨).  실제로 MD에서 장쇄는
    10 ps 안에 **떨어지지 않고 ~6.6 Å에서 멈춘다** — "탈착"이 아니라 **≈1.9 Å 들뜸 뒤 정지**.  남는 주장은
    "PC가 있으면 그 들뜸조차 없다" 이고 그건 그림이 지지한다.
  - ⚠ **거리 지표 정의가 3중으로 어긋난다**: 본문 "**F atoms**" / Fig 4 캡션 "**C and F**" / S16 캡션 "**C and F**".
    게다가 그림에서 PTFE 사슬이 **진한색/옅은색 2색**이고 **진한색 부분집합만 평균에 들어가는데 선택 규칙 미기재**.
    ⇒ 4.75→6.60 Å 라는 숫자의 신뢰도를 결정적으로 깎는다.  우리가 이식할 때는 **전-원자 평균 + 정의 명시**로.
  - **bollard 형상 = 우리 SDCP 시딩과 동형**: bollard = NMC 표면 **불연속 앵커 입자/패치 + 입자간 fibril 스팬**
    (EDS Na 균일분포) — conformal 필름이 아니라 우리 additives.py SDCP `particle` regime + `surface_frac`(AM-앵커
    분율 bias) 그림과 일치; `seed_coat` conformal 필름은 SuperP coat_block 쪽.  SDCP+PTFE 콤보 시 fibril이
    앵커입자에서 nucleate하는 bias가 그들 모델의 시딩 번역.
  - **A3 binder-cohesion 실험앵커 (계층 구분 필수)**: 계면(그들 E_ads비 25×·우리 γ비 ~10×) ≫ 시스템 peel
    **1.68×**(0.9615/0.5733 N/cm, 전극↔Al — N/cm≈J/m² 규모 96/57 = 소성산일 포함 → 우리 DFT γ 0.93 J/m²와 100×
    층위차, **비율만 전이**).  사이클 R_ct 성장(39→48 vs 68.65→91.52 Ω)·**PTFE계 NMC 2차입자 파쇄 vs PC계 무균열**
    (100 cyc) = binder cohesion↔AM 파괴 결합의 실험짝(우리 Auerbach는 압밀-접촉응력만 — driver 다름, 정성).
  - **PTFE fibrillation 하한 + 혼합 앵커**: dough 성립 PTFE **0.6 wt%**(bollard 지원; 0.2 wt% 실패) vs **2 wt%**
    (단독) = 우리 `--ptfe-fibril`/PTFE-wt 축의 첫 문헌 하한.  혼합법→2C 용량 STD **16.52→5.59(planetary)→4.28
    (ballmill×3)** = **A5 dispersion-CV 정량 실험앵커** + ADDITIVE_PROCESS(ballmill 우위) 방향 정합.
  - ⚠ **LIB 액체전해질 — 이온위상 역전**: 그들 "porosity↑(**25.90 %** vs PTFE 19.47 / PVdF 17.68 — Table S3 확정)·
    τ 1.30 = 장점"은 pore=전도체 논리 → 우리 ASSB(SE망=전도체, porosity=죽은 공간)로 부호까지 반대 — 절대 전이
    금지.  바인더 필름 E도 MPa-스케일(PTFE 3.50/PC_PTFE 0.15 MPa, 다공 시트) — 우리 ADD dict PTFE 0.30 GPa와
    1000× 층위차, 서열만.
  - ⚠ **그들 주장 중 그들 그림이 지지하지 않는 것 2개** (인용 전 확인용):
    ① **σ_ionic 1위는 PC가 아니라 PVdF_PTFE(255×10⁻⁶ S/cm)** — PC 131은 CMC 178 뒤 **3위**.  "PC가 이온전도를
    올린다"는 **PTFE-only 4.88 대비 27×** 라는 뜻일 뿐.  우리 W2 바인더별 σ_ion 페널티 세분화에 쓸 때 기준 명시 필수.
    ② **Fig 3j(PTFE 분율 스윕)가 PC_PTFE73 최적을 지지하지 않는다** — 2C 용량이 PTFE/(PC_PTFE) 0.1–0.9 에서
    **평평**(≈138–148, 추세 없음), 73(148.3) vs 91(147.9) 차이는 **0.4 mAh/g = 노이즈**.  **73 선택의 실제 근거는
    dough 성형성**(PC_PTFE91 = PTFE 0.2 wt% 는 반죽 실패, Fig S10)이고 논문도 그렇게 쓴다.  ⇒ 우리가 인용할 하한은
    "**용량 최적 조성**"이 아니라 "**fibril-web 성립 하한 0.6 wt%**" 쪽이다.
  - **부수 정정**: 90 mg/cm² areal capacity 는 본문 **15.6** vs Table S1/S2 **15.3** mAh/cm² 로 불일치 ⇒ "≈15.3–15.6"
    으로 인용.  Table S1/S2 의 Wh/kg 은 `비용량 × 3.7 V` = **활물질 기준**(집전체·분리막·전해질·케이스 제외) ⇒
    **651 Wh/kg 를 셀 수준으로 인용 ⛔**(셀 재계산이 필요하면 Table S4 부품 질량 사용).

- **★★★ Kang(bollard) vs Han(ICEP) 정면대조 — "음이온성 바인더의 산성기(−COO⁻ / −SO₃⁻)를 계산에서 어떻게 다루나"**
  (2026-08-29 신설.  정리본 `kb/syntheses/binder_adsorption_charge_state_2026_08_29.md`;
  digest 짝 = `papers/kang2025_bollard_anchored_binder_dry_electrode.md` ↔ `papers/han2025_icep_conductive_elastic_binder.md`.
  ★ **우리 SDCP 캠페인이 그대로 베낄 레시피가 어느 쪽인지 정하는 대조다** — 우리 −SO₃⁻ 는 ICEP 와 같은 작용기다):

  | 축 | **Kang** (Adv. Mater. **2416872**) | **Han / ICEP** (Adv. Mater. **2506266**) |
  |---|---|---|
  | 엔진 | **PFP v3.0.0 (Matlantis 범용 NNP)** — **전하 입력칸 자체가 없다** | **CASTEP 평면파 DFT** — 전하 지정 가능 |
  | 슬랩 | NMC**622** `R-3m`, fully lithiated, **2×2×1**, 진공 **40 Å**, 하반부 고정 | NMC**811** (001), Ni:Co:Mn 8:1:1 (32/4/4), **8층**, **5×4 초격자**, 하단 2층 고정, 진공 **>15 Å** |
  | 이론수준 | NNP (Gaussian16 B3LYP 는 **FTIR 진동수 전용**) | GGA-PBE · spin-pol · USPP · **TS vdW** · **U(Ni 6.0 / Co 3.4 / Mn 3.9)** · 컷오프 **300 eV** · 표면 k **Γ-only** |
  | **중성 유지 방법** | **짝이온을 계에 넣는다** — Na⁺ ×2 (sodium CMC 라 실제로 존재) | **양성자를 슬랩으로 옮긴다** — *"hydrogen transfer from ICEP_AMPS to the NCM811 (001) surface"* (Fig S13 캡션) |
  | **상태 선언** | ✅ **`PC_2Na` / `PC_1Na` / `PC_0Na`** — **이름에 Na 개수를 박았다** | ⛔ 그림 라벨 `(−H)` 뿐, **본문에 한 번도 안 나온다**(본문은 *"dissected into **two** … ICEP_AN and ICEP_AMPS"*) |
  | **상태별 논의** | ✅ 세 값(**−2.24 / −1.12 / −0.37 eV**)을 본문에서 비교하고 **Na 개수가 세기를 정한다**고 명시 | ⛔ 본문에 **수치가 하나도 없다**. *"AMPS > PVDF"* 부등호만.  값은 SI 그림에서만: **AMPS(−H) −2.243 / AMPS −1.819 / PVDF −0.703 / AN −0.162 eV** |
  | 자기상태 정책 | 해당 없음 (NNP) | ⛔ 없음 — spin-pol + U 인데 **FM/AFM 미기재**, H 이동으로 환원된 TM 의 스핀 선택도 미기재 |

  - **⇒ 이 축에서는 Kang 이 낫다.** 둘 다 "중성을 유지한다"는 같은 원칙을 지키지만, **Kang 만 그 상태를 이름 붙여
    선언하고 본문에서 논했다.**  ICEP 의 `(−H)` 와 `intact` 는 **0.424 eV(−2.243 vs −1.819) 차이**를 만드는데,
    그 선택이 무엇이었는지 본문 어디에도 없다 — **estimand 가 그림 라벨 괄호 안에 숨어 있다.**
  - 🔴 **유보 — Kang 의 3분류는 "사전 설계"가 아니라 "사후 분류"다 (2026-08-29 SI Figure S15 로 확정).**
    근거 3중: ① 본문 문장 순서가 *"rotated through **15** different configurations … The adsorption states **were
    classified into** three primary categories"* (회전 → 계산 → *그 다음* 분류) · ② **Fig S15 실물 판독에서
    class 크기가 8 / 3 / 4 = 15 로 정확히 맞는다** (사전 설계였다면 5/5/5 같은 균형 배분이 나왔을 것) ·
    ③ 라벨 자체가 **완화 *후* 결과의 서술**("Na 몇 개가 표면 O에 붙었나")이지 입력 조건이 아니다.
    ⇒ **판정: Kang 의 우위는 "상태에 *이름*을 붙이고 본문에서 논했다"까지이고, "상태를 *미리* 선언했다"는 아니다.**
    partition 을 결과를 보고 정했으므로 우리 규율(estimand)로는 **여전히 위반**이다.  두 논문의 등급:
    **ICEP = 선언 없음 < Kang = 사후 명명 ≪ 우리가 해야 할 것 = 사전 선언(목표)**.
  - ★ **가장 중요한 한 줄 — 결합 세기를 정하는 것은 −COO⁻ 가 아니라 "Na 가 몇 개 다리를 놓느냐"다**
    (**−2.24 → −1.12 → −0.37 eV**, 25× 스팬).  Fig S15 확대 판독으로 모티프도 확정: 각 Na⁺ 가 위로 카복실레이트
    O 2개(4원환 킬레이트), 아래로 **표면 O 2개**에 배위 = `–COO⁻ ··· Na⁺ ··· O²⁻(surface)` **양이온 브리지**.
    **유기 음이온기가 산화물에 직접 붙지 않는다.**  ⇒ **짝이온 조성이 결과를 지배한다.**
    ICEP 쪽도 같은 구조다 — `(−H)`(양성자를 슬랩에 넘김) vs `intact` 가 0.42 eV 를 가른다.
  - **⇒ 우리 SDCP 로의 이행 (−SO₃⁻ 는 ICEP 와 같은 작용기다)**:
    - 우리도 **짝이온(Li⁺)/양성자 배치를 정하지 않고 돌리면 같은 함정**에 빠진다 — 재는 것이 술폰산–표면 결합이
      아니라 **Li⁺ 브리지** 또는 **표면 양성자화 에너지**가 된다.
    - `kb/methodology/estimand_before_running_2026_08_28.md`: *"admissible state 가 여럿인데 선택·집계 규칙이
      없으면 scalar estimand 는 정의되지 않는다."* → Kang 의 `PC_nNa` 는 **그 선택 규칙을 이름에 박은** 사례로
      인용할 수 있다(단 **사후 명명**이라는 단서 포함).
    - 회신 O: *"고치는 법은 전 계에 같은 NUPDOWN 값이 아니라 같은 **state-selection policy**."* →
      우리 estimand 카드에 **`X(짝이온 종·개수·초기배치·양성자 귀속)` 을 사전 선언**하고,
      가능하면 **짝이온-중성화 경로 / 대전계+보정 경로 둘 다** 계산해 차이를 보고한다.
    - ⛔ **"결과 보고 3분류 → class 평균"(Kang) 도, "괄호 라벨로만 표기"(ICEP) 도 우리는 하지 않는다.**
      → `db/governance/decisions.json` 등록 대상.

- **★ Han 2025 (ICEP, 실험+DFT흡착, 액체 LIB 습식) — binder 역학·접착 앵커 + coat-morphology + 전극-스케일 유효 E 실측**
  (digest `papers/han2025_icep_conductive_elastic_binder.md`; Kang(J) bollard와 자매 — 그들 *건식 앵커-입자+fibril*,
  이들 *습식 conformal-coat*):
  - **binder 3-morphology 분류 완성(화학×공정이 형상을 정한다)**: **ICEP = NCM811 위 ~7 nm 균일 coat**(습식,
    수소결합 구동 — DFT NCM811(001) AMPS −1.8~−2.2 eV ≫ PVDF vdW −0.70) / **PVDF = aggregate**(습식, 약흡착
    → 산발 응집) / **PTFE = fibril**(건식 전단, Lee2025·우리 CBD) (+Kang(J) bollard = 앵커입자+fibril 하이브리드).
    ★ **시딩 규칙 흡수: coat(7 nm)는 sub-voxel(우리 복셀 ~0.14 µm의 1/20) → resolved 상 금지, 계면 성질
    (접촉 conductance/coverage modifier)로**; fibril/앵커입자만 resolved 시딩(additives.py).
  - **A3 `--coh` 역학 앵커**: 필름 인장 연신 **283 %**(PVDF 31.8)·flow **~2.7 MPa**(digitized) = binder-bridge
    인력 σ 스케일; SAICAS 박리 **0.27 N@1 mm ≈ 270 N/m**(우리 환산; cohesion 0.29 N ≈ 290; PVDF 40/70) —
    apparent peel(소성 소산 포함) → Bucci 고유 G_c 4 J/m²와 층위 다름, bond-파괴에너지 **상한측**으로만.
    ⚠ **필름 E는 프로브 3-decade 스프레드**: 나노압입 6.03 GPa(표면 유리질 hard-block) vs 인장 초기 ~10–25 MPa
    (digitized, 벌크 엘라스토머 망) → MPM binder상 E는 MPa-급(bulk)으로, 6 GPa 입력 금지.
  - **전극 나노압입 E 1.57 GPa ≈ 우리 MPM champion E_eff 1.53** — 물리 기원 다름(다공 폴리머-복합 압입 vs
    granular 연화 프록시; 우연 일치 flag)이나 **"전극-스케일 유효강성 O(1 GPa)" 밴드의 실측 동반자**(구성상
    벌크 E 수십~수백 GPa가 전극 스케일에서 1–2 GPa로 내려온다는 우리 서사의 외부 실측점). PVDF 전극 0.11 GPa
    = binder가 전극 유효 E를 10× 흔든다는 실측 → binder 역학이 전극-스케일 modulus의 1차 변수.
  - **binder→AM 파괴 커플링(직접 구조 증거)**: 사이클 후 nano-CT/TXM — PVDF 분쇄(pulverization)+입계균열 vs
    **ICEP 무손상**; rock-salt 상전이층 3.1 vs 11.3 nm → binder 접착·탄성이 균열 전파/박리 억제. ⚠ driver =
    *사이클 Li-구배*(습식 건조응력 + 탈리튬) ≠ 우리 압밀-Auerbach 접촉응력 — A3 bond 도입 시 fracture 축
    기대효과의 *방향* 근거로만(정량 전이 금지). 건조 모세관응력-균열 축 자체는 습식 전용(우리 건식 무관).
  - **모델링 패럴렐:** 그들 FEM = 2D **Voronoi 다결정 NCA + cohesive-zone 입계 박리(취성), damage scalar D(0→1)**,
    전변형 ε = ε^e + ε_d (ε_d = Ω/3·Δc_Li, Ω = 5.9 % 부피변화).  우리 MPM = 3D/2D **J2 연속체 소성 *형상* 흐름(연성),
    누적소성변형 Σdg**.  ★ **둘 다 연속체 + 손상/소성 변수**지만 **파괴 메커니즘 다름**: 그들 *취성 입계 cohesive 박리*
    ↔ 우리 *연성 소성 void-fill*.  damage D ↔ Σdg는 *개념* 대응(동일시 금지).  ⇒ **시간축 분업**: 사이클 chemo-
    mechanical = cohesive-zone(랩 FEM), 압밀 plastic = J2(우리) → frame[5] 확장(MPM 문서에 명문화 제안).
  - **★ 크기-의존 파괴 (우리 Auerbach/fracture-aware σ의 *크기* 방향을 못 박음):** **큰 입자(10 µm)가 작은 입자
    (3 µm)보다 압도적 균열** — c_Li 구배 **~10×**, σ_Mises 구배 큼, **damage→1 다중 입계(완전박리)**.  우리 DEM
    fracture(AM_P 92:8 8mAh서 37–40 % cracked)·f_intact·frac_severe는 *크기-의존성 명시 안 함* → **AM_P(큰 다결정)
    일수록 fracture↑** 하도록 Auerbach 임계를 입경-스케일링(σ_crit ∝ 1/√d 또는 접촉응력 ∝ 입경)으로 보강.
    - ⚠ **driver 다름 명시:** 그들 = *사이클 Li-구배*(NCA/LPSCl 계면분해 → 농도·응력 불균일); 우리 DEM = *압밀 접촉
      응력*(Auerbach).  "큰 입자 깨짐"은 공통이나 *원인이 다름* → 우리는 *압밀-시점* 균열만 표현(접촉응력 ∝ 입경 버전
      흡수), *사이클* 균열은 frame[5] 미보유로 명시.  Lee2025 "PC-NCM 깨짐/SC-NCM 무손상"·우리 DEM AM_P 파괴와 같은
      "다결정 2차입자가 깨진다" 계보.
    - ⚠ **2026-09-26 [Zhang26XCT] — 압밀 DEM 의 "큰 입자 = 큰 힘" 은 파괴 판정이 아니다.**
      (`papers/zhang2026_xct_dem_cathode_calendering_peel_calibration.md`, 액체계 LIB NMC111, 파괴 모델 없음)
      그들 Fig 9 는 큰 입자가 더 많은 접촉과 더 큰 힘(최대 ≈177 mN @200 MPa, figure-read)을 진다는 것을 보이지만,
      **같은 힘이면 큰 쌍의 Hertz 면압이 더 낮다** (177 mN: 16–16 µm ≈9.7 vs 6–6 µm ≈18.6 GPa, `derived(ours)`, 카드 §12 D7).
      ⇒ 위 입경-스케일링을 넣을 때 판정량은 **원시 힘이 아니라 크기 정규화량**(Auerbach 임계하중 ∝ R 대비 힘, 또는 면압/강도)이어야
      한다.  힘 산점도만으로 *"큰 입자가 더 잘 깨진다"* 를 인용하지 말 것.
      ★ 실제로 정본 `wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem` 의 **σ_F = P_f/D²** (평판 207 ± 49 · 원뿔 67 ± 21 MPa)
      로 그들 Fig 9 의 짝지은 접촉(각 접촉이 두 입자 지름에 두 번 찍혀 있다)을 정규화하면, 가장 과응력인 것은 **큰 입자에 끼인 작은 입자**
      (163 mN 접촉의 4.7 µm 쪽 ≈ 7 GPa ≈ 평판 강도의 36배)이고 꼬리는 **30 MPa 에서 이미 평판 강도에 닿는다** (카드 §12 D7b,
      NMC811 기준을 NMC111 계에 댄 **방향 감각만**).
  - **계면 화학열화 → 균열 (우리 *전혀* 미모델 축):** "**NCA/LPSCl 계면분해(XPS: Li₂Sₙ 163.0·PO₄³⁻ 134.4 eV) →
    Li-구배 → 응력 → 균열**" 인과 = 우리가 안 다루는 *계면 화학* 축.  **LZO 6–8 nm 비정질 코팅**이 이를 패시베이션
    (XPS 부산물 억제 → 구배·damage 모두 완화, Fig 5f–h) → 우리 coverage(*기계* 접촉면적)와 **종류 다른** *화학*
    코팅(backlog A4 carbon coating과도 다름).  future "계면" 축의 실험 근거로 기록.

- **📌 Li(Yang) 2026 ECER 리뷰원고(심사중) — 기계축 물성·chemo-mech 결합의 리뷰 좌표 (C축 물성 입력 + A10 시간축)**:
  - **물성 앵커**: **E(황화물) 10–30 GPa**(우리 real 22–24 정합; E_eff 1.35/1.53=연화 프록시 서사 유지) ·
    **K_IC 0.2–0.4 MPa·m^½**[122–124 McGrogan 계열] = SE 취성균열(backlog D6, damage/cohesive-MPM) 구현 시 물성 입력.
  - ★ **임계입경 규칙**: 계면반응 부피팽창 하 **>~3 µm → 탄성변형에너지 축적 → 파편화** / **<1 µm → 협조변형(균열 회피)**
    [72,74] = 우리 r_SE 크기효과·Cronau(r_SE)·A9 크기-파괴 압밀분의 독립 문헌 지지 — fracture-aware σ(f_intact)와 연결.
  - **chemo-mechanical 결합 파괴**(§4.1.4): CAM 팽창수축 ↔ SE 산화분해 **부피수축** 역방향 → 계면 응력집중 누적 → CAM
    균열·2차입자 파편화·SE-CAM 접촉 상실; in-situ 측정 "전해질 산화 부피변화가 응력축적 주요 원인"[141 operando pressure]
    = 우리 MPM 응력장·void-fill이 표현할 물리의 *사이클* 구동판(A10 공백; Bucci·Alabdali 계열과 같은 칸).
  - **음극 압밀역학 곡선**: 합금 음극 **상대밀도 vs 정규화압력 σ/σ_y**(액체 vs SE, Al/Sn/In)[210 Nat Mater 24,907] +
    "stack pressure를 합금 σ_y에 정합"[209] = 우리 Heckel/σ_y 언어가 음극 설계에 등장한 외부 사례.
  - **덴드라이트 wedge-opening**[177 Ning Nature 618]: 균열 후단 Li 주입 쐐기 → K_IC 초과 시 관통 — 우리 fracture 모듈
    (양극 복합재 Auerbach)의 음극판(미보유; Li금속·분리막 SE 없음) — over-claim 금지 경계 명확.
  - ⚠ 리뷰의 "황화물 소성 변형성"은 정성 서술 — CONTACT-소성 vs SHAPE-소성 구분 없음; frame[1]/[2] 구분을 소급 적용하지
    말 것. 기계 수치는 재료군 대표값(LPSCl 특정은 Sakuda 24·Kang/Bazzoun 22.1이 더 정밀).

- **★ Nam 2026 primer (`nam2026_primer_layer_dry_electrode_collector`) — frame[5] 의 "빈칸"이 문헌에 노출된 사례 + 소성분율 실측**:
  - 그들 **기전 서사 = "Super P-rich primer 는 비가역(소성) 변형으로 mechanical interlocking 한다"** 인데, **이를
    시뮬레이션하지 않는다** — DT 모델은 AFM 지형을 **정적 기하로 import** 하고 AM 을 **패킹 배치**할 뿐,
    **라미네이션/캘린더링 압축 물리가 없다.** ⇒ Varkey·Bazzoun·Duquesnoy 에 이어 **frame[5] 4번째 독립 확증**
    (형상/순응 소성이 빠진 최전선 논문).
  - ★ **그런데 이번엔 검증 타깃까지 숫자로 나와 있다**: 상대 접촉면적 **1.00 (C100) / 1.54 (S100) / 1.72 (S50C50)**.
    구성도 우리 scaffold-MPM 에 이상적 — **AM(NCM, ~140 GPa) 고정 + primer 만 소성**, 강성비 **~10³**
    (primer E ≈ **50–150 MPa**, 우리 SE↔AM 대비보다 훨씬 극단). ⇒ **P-6: MPM 으로 primer 순응 → 접촉면적 예측 →
    1.00/1.54/1.72 대조 = "남의 논문의 미검증 기전"을 우리가 검증하는 논문성 있는 과제.**
  - **소성/탄성 분율의 드문 실측**: 나노압입 **탄성회복비 61.5 %(S100) → 93.5 %(C100)** = 비가역 분율 **38.5 → 6.5 %,
    ~6 배**; 독립적으로 **E/H = 12.5 → 2.2 (5.7 배)** 도 같은 방향(소성지수 ψ ∝ E/H). 두 무관한 지표가 같은 결론.
    ⇒ **우리 δ-overlap 소성 프록시/Stage-E 소성면적의 "얼마나 소성적인가"에 대한 외부 스케일 감각.**
    ⚠ **대상이 카본/CMC primer 층**이지 LPSCl 이 아니다 → **CBD·carbon·PTFE 상**의 후보 파라미터이지 **SE 값 아님**.
  - ⚠ **접착 345–586 N/m 을 G_c 와 등치 금지** — SAICAS 는 마이크로블레이드가 전극층을 **절삭하며 소산하는 전체 일**
    (소성절삭+마찰+계면분리) 이라 차원만 J/m² 와 같을 뿐 **계면 파괴에너지가 아니다.** 우리 Bucci **G_c 2.8±1.8 J/m²**
    와 100× 차이는 물성차가 아니라 **측정량 차이**. 쓸 수 있는 건 **상대비(+30…+70 %, 조성 스팬 1.31×)** 뿐.

- **★ Luan 2025 AFM — frame[5] *5번째* 독립 확증 + PTFE fibril 실사 + 층 계면 설계지침.**
  - ★★ **판정: 입자-레벨 시뮬이 전혀 없다.** COMSOL phase-field 는 **2-region 균질 연속체**(Table S1 이 각
    region 의 SE 부피분율만 지정)로, **입자·접촉·공극이 없다.** Fig 4a–c 의 구(球) 그림은 **개념 모식도**이지
    계산 도메인이 아니다. σ_e 조차 **미공개 퍼콜레이션 상관식** 2점(0.5 %/0 % carbon)으로 주입한다.
    ⇒ **Varkey(구형 DEM·형상소성 없음) → Bazzoun(구형 DEM+RNM) → Duquesnoy(제조 DEM+ML) → Nam(DPE)** 에 이어
    **다섯 번째**이고, 앞의 넷과 성격이 다르다: **이번엔 DEM 조차 없다.** 즉 산업 파일럿은
    **"설계는 층 단위 조성으로, 미세구조는 안 푼다"** ⇒ **우리 DEM(패킹·접촉망 σ) + MPM(소성 형상)이
    그 빈칸 전체**라는 사실이 *실증 스케일에서* 확인된다.
  - ★ **PTFE fibril 실사 (Fig 6e, 2 µm 스케일)**: 건식 롤프레스 후 PTFE 가 실(fibril)로 늘어나 CAM 입자를
    묶고 있는 SEM. 우리 **F1 PTFE 브릿지 훅의 형태 근거** 확보. ⚠ 다만 **fibril 직경·밀도·강성 수치 없음**
    → 여전히 **훅만**, "PTFE = 절연 배선, 기계 기여 0" 규약은 그대로(§F1).
  - ★★ **Phase-5 층 계면 설계지침 (Fig 6d)**: 두 층을 따로 만들어 롤프레스로 합친 뒤 단면 SEM 에
    **뚜렷한 계면이 없다**(stated: *"no clearly distinguishable interface"*; PTFE fibril 이 층을 가로지름).
    ⇒ **우리 Phase-5 z-stacking 에서 날카로운 조성 계단을 만들면 비물리적** — smooth interface(혹은 수 µm
    혼합대)로 가야 한다. 현행 2D synth 는 z-band 를 지원하나 **계면 폭 규약이 없다 → 추가 필요.**
  - CAM 균열·응력·팽창: **다루지 않음**(XRD (003) broadening 증가를 "구조 무질서·응력 축적"이라 한 줄 언급뿐).
    우리 Auerbach fracture·MPM 응력장·A10 사이클 chemo-mech 는 그대로 우리 고유.

- **★★ [Zhang23] (Joule 2023, `papers/zhang2023_pfib_multiscale_imaging_4d_thick_cathode.md`) — 열화를 *관측*한 쪽 vs *모델링*한 쪽 (정확한 상보)**
  (⚠⚠ 액체 LIB. 균열/접촉손실은 **NMC811 고유 기계현상**이라 정성 전이 가능성이 상대적으로 높다):
  | | 그들 (Zhang23) | 우리 |
  |---|---|---|
  | **입자 균열** | **관측만** — 균열/NMC **7.13 → 7.77(+9 %) → 8.85 %(+24 %)**; 원분말 **0.12 %** | **모델만** — Auerbach, **CZM Bucci G_c 2.8±1.8 J m⁻²**(K_IC 0.2–0.4 MPa·m^½ 환산 3.24 와 16 % 차 = 독립 이중화), fracture-aware Holm `f_intact`, MPM crack-void |
  | **AM↔CBD 접촉손실** | **관측만** — NMC–CBD 접촉면적/NMC 표면적 **29 → 26 → 23 %** | **모델만** — `cycle_contact_ledger` f_broken·A_rel·R_ct 몫·σ_rel·Γ\*; 첫 실런 **mono R_ct 1.05× vs bimodal 1.51×** |
  | **계면상(CEI/SEI)** | **처방 저항막** `ΔΦ = (Z/σ_CEI)·i`, **kinetics 없음·두께 불변**; 분포는 **16구역 평균 5→20 nm 선형 + 구역내 가우시안 σ=0.15µ**(전체 3–28 nm), cryo-TEM 실측(20 vs 5 nm)에 맞춰 **입력** | **R_int(N) 다항 분해**(R_contact[Holm+R_ct] + R_tort + R_chem(N) + R_collector(N) + Δ_special), 성장은 **assumed-form 밴드** |
  | **kinetics** | **없음**(SI 가 자인) | **없음**(양끝 고정 assumed-form) — **무승부** |
  | **역학 일반** | **모델에 전혀 없음** — 압밀·응력장·소성·형상변화 0 | DEM 압밀 + **MPM J2 진짜 형상소성**(코어보존+경계평탄화 SEM 정합), 부피보존 void-fill, 누적소성변형장, Heckel P_y 138 |
  - ★★ **되먹임 사슬이 모델로 닫히지 않는다(그들 한계)**: 논문이 주장하는 사슬은 *"불균일 CEI → SOD 불균일 →
    균열 → 접촉손실 → 전자망 약화"* 인데, **관측된 −20 % 접촉손실이 모델의 σ_CBD 나 반응면적으로 되먹임되지
    않는다.** 즉 **사슬의 절반은 모델 밖**이다. ⇒ 우리 A10 접촉원장이 **정확히 그 닫히지 않은 반쪽**을 한다
    (단 우리는 관측이 없다) = **frame[5] 상보의 교과서적 사례.**
  - ★ **우리가 가져갈 형식 2개**: (a) **정규화 규약** — 균열은 *이차입자 부피*로, 접촉면적은 *AM 총표면적*으로
    나눠 보고(샘플 간 입자밀도 차 제거). 우리 fracture/coverage 지표도 같은 규약을 쓰면 외부 대조가 열린다.
    (b) **계면상 z-처방 레시피**(16구역 선형 + 가우시안) → 우리 STEP5/R_int(N) 의 assumed-form 을
    **문헌-형식으로 승격**. **값은 액체 전용이라 황화물 것으로 갈아 끼울 것.**
  - ⚠ **coverage 와 직접 비교 금지**: 그들 "접촉면적 29 %"는 **NMC 표면 중 CBD 와 닿은 비율**이고, 우리
    coverage 는 **AM 표면 중 SE 가 덮은 비율**(Hertz 16 % / Tabor 52 %, real_14)이다. **상대(CBD vs SE)가
    다르므로 값 비교는 무의미** — 변화율(−10 %/−20 %)의 **크기 감각**만 쓸 것.

- **★ Alabdali 2023 (`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`) — 소성이 *한 층도* 없다 (Weitze 보다 한 칸 아래).**
  - 접촉 = **LJ(12-6 점착·반발) + 순수 Hertz(항복 캡 없음) + Coulomb 마찰**.  **형상변화·잔류겹침·void-fill 전부 부재**,
    springback 도 없다.  ⇒ **접촉모델 층위지도**: `Schreiner EEPA(접촉소성) ≳ Varkey Thornton–Ning(접촉소성)
    > Weitze JKR(탄성+점착, 형상 resolved) ≳ 본 논문(탄성+점착, 구)` — **SHAPE 소성은 넷 다 없음 = 우리 MPM 고유 칸**
    (frame[5] *4중* 독립확증으로 갱신).
  - ★★ **소성 부재가 *관측량을 망가뜨린 자리*가 눈에 보인다**: δ_e 가 **30 % 압연에서 정점(3.27 S/m) 뒤 50 %에서
    1.63 S/m 로 반토막**나고, 저자는 *"the partial occupation of the volume of CBD particles by other materials due to
    high pressure, **which is a limitation shown by the model**"* 이라 적고 **"이 모델은 압연도 ~35 % 까지만 쓸 만하다"**
    고 스스로 유효구간을 좁힌다.  **우리 해석**: 소성으로 흐르지 못하는 강체 구가 서로를 밀어내며 CBD 상을
    기하적으로 잠식하는 것 = **연화·소성 부재의 직접 대가**.  Fig 3c 가 그 자리를 보여준다(상부 24–28 µm 에서
    pore·CBD → 0.03–0.05, AM → 0.74).
  - ★ **우리 쪽 양방향 진단 실험**: 우리 DEM+MPM 압밀 스윕에서 **같은 비단조 붕괴가 나오면 안 된다**(소성이 있으므로).
    안 나오면 "강체-구 인공물" 진단이 교차검증되고, 나오면 우리 첨가제 상 처리(CBD 대응 = VGCF/SDCP)를 의심해야 한다.
  - ⚠ **헤드라인 "최적 압연도 ≈ 40 %"(δ_e/τ_g 최대)는 저자 자신의 유효구간(≲35 %) 밖**이고, 분자 δ_e 가 이미
    인공적으로 꺾인 뒤에 생긴 최대다(δ_e↓·τ_g↓ 구간에서 비의 최대 위치는 분자의 인공붕괴가 정한다).
    ⇒ **그 40 % 를 정량 인용하지 말 것.**

- **★★★ PyCompact 2026 (`pycompact2025_dem_mpfem_workflow`) — 층 3(입자 형상 소성)이 *연속체 소관*임을
  제3자가 문장으로 적고 구현했다.  단 우리에게 불리한 칸이 하나 있다.**
  (⚠⚠ **Fe–Si–Al–P 금속분말 @1400–2000 MPa** — 절대값 전이 0건, 방법론만.)
  - **① 인용 가능한 제3자 진술 3종** (원문): DEM 은 *"assumptions of rigid or simplified particle shapes
    that **neglect internal deformation**"* / MPFEM 은 *"each particle is modeled as a **deformable finite
    element body** … localized plasticity at contact points"* 이고 그것이 *"**essential** for accurately
    predicting high-pressure compaction behaviour"* / 대칭으로 균질화 FEM 은 *"**overlooks the discrete
    nature of particles**, leading to inaccuracies in modeling **low-density stages where particle
    rearrangement dominates**"*.  ⇒ **frame[5] 분업(DEM=재배열·패킹 / 연속체=형상소성)이 우리 편의가
    아니라 방법론의 구조**라는 논증이 외부 문장으로 닫힌다.  ⚠ "essential" 은 **그들의 고압 금속압축
    맥락**이므로 한정어와 함께 인용할 것.
  - **② 층위지도 갱신** — 이 논문은 **접촉 LAW 층(Luding/EEPA/Thornton–Ning, 우리 "경로 A")을 통째로
    우회**하고 입자마다 tet 메시를 깐다.  PEEQ **1.3(=130 %)**, 구 → 다면체(Fig 4e/f).
    ⇒ 한 줄 규칙: **"층 3 에 도달하는 길은 둘뿐 — 입자마다 연속체를 메시하거나(MPFEM), 입자 없는
    연속체로 상 전체를 흘리거나(MPM).  접촉 LAW 를 아무리 정교화해도 층 3 에는 못 간다."**
  - **③ ★ PEEQ 무늬가 우리 MPM champion 과 같다** — 접촉/네크 붉음(0.8–1.3) + **코어 파랑**(0.1–0.3)
    = **core-preserved + boundary-flattening**.  우리가 SEM 으로 맞춘(`vis_zoom ④`, E 1.53/σ_y 0.15)
    그 무늬를 **다른 재료·다른 이산화(Lagrangian FE)** 가 재현한다 ⇒ 형상소성 morphology 가
    **재료·이산화에 둔감한 보편 무늬**라는 (약한) 증거.
  - **④ ⚠ 우리에게 불리한 칸 = 접촉과 형상소성을 *한 이산화 안에서 동시에* 갖는다.**
    | | 명시적 접촉 | 진짜 형상소성 | 그래서 필요한 우회로 |
    |---|---|---|---|
    | **우리 DEM** | ✓ 강체 구 접촉망 | ✗ | **Stage-E** (겹침 δ → 소성 접촉면적, Tabor/volume 캡) |
    | **우리 MPM** | ✗ 격자 암묵(같은 셀 = no-slip 융합) | ✓ | **기하/변형 coverage** (Hertz 0.13 / Tabor 0.26 µm 밴드) |
    | **MPFEM** | ✓ penalty + Coulomb µ | ✓ | 없음 |
    ⇒ MPFEM 이면 **변형 접촉면적 a(δ) 위에서 Holm 협착저항**을 바로 계산할 수 있다 =
    **Stage-E 근사의 상위 대체재가 원리적으로 존재한다.**  그들 Fig 3(f) 는 µ 0.1→0.3 이 RD 를
    **84.2→86.0 %**(digitized) 움직인다고 보여준다 = 우리 MPM 이 통째로 못 갖는 자유도.
    ⚠ 단 **이 논문은 전달물성을 한 번도 계산하지 않는다** — 가능성이지 실증이 아니다.
  - **⑤ 그럼에도 우리 규모에선 MPM 이 옳다 (비용이 자릿수)**: 그들 실측 **569 입자 / 2000 el = 9 h**
    (Table 1 — CPU 수는 인쇄 없음; **24 CPU 는 Table 3 의 Coarse 7 h** 에만 붙는다 · 2026-11-11 정정, 아래 환산은 24 CPU 로
    같다고 놓은 산술), 입자수 스케일 지수 **1.34–2.43**(Table 1).  `derived(ours)` 우리 real_14 의 **SE 32,832 개**
    로 환산하면 입자수만으로 **22–164일**, ⌀1 µm 의 **explicit dt 벌금 ×16** 을 곱하면 **≈1년**(24 CPU),
    요소 **65.7 M**.  ⇒ 방어 가능한 문장: *"MPM 을 고른 이유는 침대 규모와 대변형 견고성이지 접촉
    표현의 우수성이 아니다."*
  - **⑥ ★ 실행 가능한 절충 (신규 백로그)**: **소형 SE-only REV(100–500 입자)** 를 OpenRadioss MPFEM 으로
    한 번 돌려 **변형 접촉면적 a(δ) 분포**를 뽑고, 그것을 **우리 Stage-E 의 외부 검증**으로 쓴다.
    그들 실측 스케일이면 **수 시간~하루 급**.  성공하면 *"Stage-E 는 근사인가 정당한가"* 를 처음으로
    외부에서 잰다.
  - ⚠ **그들 쪽 결함도 함께 기록** (2026-11-11 고쳐 씀 — 카드 §9.1): Fig 3(e) 의 다섯 점은 `digitized` 1641 · 1529 · 1469 ·
    **1398 · 1379** MPa 라 마지막 증분이 −1.4 % (그림은 평탄화 = 저자의 "convergence" 와 맞음) 인데, 본문은 2500 점을
    **1310 MPa** 로 적는다 (그림과 ≈70 MPa 어긋남 — 어느 쪽인지 [미확인]).  실제 선택 근거는 본문이 밝힌 **런타임
    9 h vs 36 h** 다.  ~~"2000→2500 el 에서 −5 % 로 단조 감소 · 우리 CL-41 과 같은 상황 · 다른 라벨"~~ **⛔ 철회** — 옛 판독
    (2000 ≈1375) 과 본문 2500 값 (1310) 을 섞은 산술이었다.
  - **⑦ ★★ 넘겨받는 과정 (2026-11-11 보강 — 카드 §4.7 · 대조 표 §15.6)**: 넘기는 것 = **(x, y, z, r) CSV 하나** (p.2 · Fig 2a
    *".CSV File (x, y, z, r)"* — ID 는 CSV 칸에 없고 FE 쪽 pid = i 로 다시 매김 · DEM cm → mm ×10) · 넘기는 때 = **중력 침강
    뒤 · 가압 전** (넘긴 순간 충전율은 미인쇄 — FE 판독으로 압력이 뜨는 점의 기공 Fine 42.8 · Coarse 42.4 %) · 넘긴 뒤 = 구마다
    사면체 메시 (평균 2000 요소/입자) + 벌칙 접촉 *"preventing physical overlap"* (p.3) — **겹친 구 · 틈 · 재평형 · 초기 응력 ·
    펀치 속도 · 질량 스케일링 · 준정적 판정은 원문에 없다**.  두 풀이의 마찰이 다르다 (DEM 0.5 ↔ FE 0.2 = 실험에 맞춘 값 하나).
    DEM 재료 값 (E · ν · 밀도) 은 사용자 템플릿 `sample.txt` 안 — 원문 미인쇄 (p.3).  ⇒ **넘김 시점은 우리 계획 (느슨한 충전부터
    한 모델로 · 정독 지시서의 단계 4–6 · 후보 B = 이 논문의 꼴) 과 같고 우리 지금 (압밀이 끝난 덤프 골격) 과 정반대** · 넘긴 직후의
    겹침 · 평형 처리는 이 논문도 적지 않은 빈칸 → 결과 전에 정할 항목.
- **★★★ Demirtas & Klinzing 2021 (Merck, Powder Technol. **391** (2021) 34–45) — 층③("입자 *형상* 소성은 DEM 이
  아니다")의 *제3자 진술* + *실증*** (digest `papers/demirtas2021_mpfem_hollow_sphere_die_compaction.md`):
  > ★ **바로 위 PyCompact 항목과 형제다** — 둘 다 MPFEM 이고 둘 다 층③을 문장으로 적는다.  **겹치는 부분은
  > 위에서 읽고**, 여기서는 **겹치지 않는 것만** 본다: ⓐ **서론이 층①·②의 원전을 이름으로 지목**하고
  > "그 처방들은 보정 의존적이고 비싸다" 까지 적는 것 · ⓑ **접촉 개구(contact opening)** 라는 위상 사건 ·
  > ⓒ **응력 수렴 ≠ 접촉면적 수렴** 을 *한 그림에서* 정량으로 · ⓓ **재하율 미통제** 라는 반면교사 ·
  > ⓔ **중공 입자**(내부 공극) 라는 별도 주제.
  > ⚠ 두 논문은 소재도 압력도 다르다 (PyCompact = Fe–Si–Al–P 금속 @1400–2000 MPa / 여기 = HPMCAS 고분자 @≈50 MPa)
  > — **비용·RD 숫자를 서로 섞지 말 것.**
  - ★★★ **인용 가능한 원문 (p.35, §1)**: DEM 은 *"cannot compensate for the **deformed particle surfaces** during
    compaction, which plays an essential role in **determining the contact pressure** between contact pairs"* 이고,
    그래서 *"DEM requires a **plastic-contact law** [Storåkers 1997 / Vu-Quoc 2001] to accurately represent the plastic
    deformation"* 이며, 고밀도용 최신 처방 [Agarwal–Gonzalez 2018 · Garner–Zavaliangos 2018 · Gonzalez–Cuitiño 2012 ·
    Harthong 2009 · Tsigginos 2015] 은 *"require **particular calibration methods**, which increase the computational
    cost of DEM"*.  MPFEM 은 *"**unlike DEM, particles are enriched with a full mesh of finite elements**"*.
    ⇒ **우리 3층 지도의 층①(LAW)·층②(면적)·층③(형상) 구분이 외부 논문 서론에 거의 그대로 적혀 있다.**
    ⚠ 같은 문단의 *"particles are modeled with simple line elements"* 는 DEM 서술로 부정확 → **인용 금지**.
  - **실증(그림)**: 입자마다 C3D8R ~1650 요소 → RD 0.235–0.453 → **0.90** 압밀에서 **구형 유지(d/w 2.5) → 평탄화 →
    좌굴(d/w 10)**, 그리고 *"contact that was **initially made has now opened**"* (Fig 9).
    ★ **중심은 계속 가까워지는데 접촉이 사라지는 사건** = 강체 구 DEM 이 **원리적으로** 못 내는 위상 변화이고,
    **우리 MPM(단일 속도장 → 접촉면이 용접됨)도 못 낸다** = 우리 사각.  eSEM/XRCT 로 실물 확인(Fig 12, 13).
  - ⚠⚠ **이 논문은 우리 MPM 도 비판한다** (같은 서론, p.34–35): 연속체는 *"does not incorporate the individual
    particle characteristics"* · *"does not allow for discrete prediction of particle-particle interactions or the
    influence of particle physical properties (e.g., size and size distribution)"*.
    ⇒ **우리 자체 실측과 같은 방향**(CORRECTION 2: 소성 MPM 은 Furnas dip 재현 불가 · SE-rich 과압축).
    **원고에 앞 절반만 인용하면 §F1 위반** — 정직한 형태는 *"they name a DEM limit **and** a continuum limit;
    our DEM+MPM division of labour answers **both**"*.
  - ★ **크기 무관성 = 우리 "size effect is PACKING, not overlap" 의 독립 확인**: d/w 고정 시 **입경 25 % 변화가
    거시 압밀거동을 유의미하게 바꾸지 않는다**(초록·결론).  크기는 **단위부피당 입자간 마찰**과 **다이필 효율**로만
    들어온다 ⇒ 고전 연속체 소성에 길이 스케일이 없다는 직접 실증.  우리 Furnas dip·`d_h` 접힘·Cronau(r_SE)는
    전부 **패킹/재료 크기의존 물성** 몫이지 구성방정식 몫이 아니라는 근거.
  - ★ **왜 우리는 ν=0.49 인데 그들은 ν=0.30 으로 괜찮은가** — 그들 입자는 **중공**이라 부피변화를 *내부 공극*이
    기하로 담당한다.  우리는 **중실** SE 라 부피를 재료가 담당하게 두면(ν 0.30 → K 1.27 GPa) **20 % 부피 압괴 →
    porosity 0 %** 로 무너진다 ⇒ **그들 파라미터 세트를 그대로 가져오면 안 되는 이유**의 깔끔한 대조.
  - ★ **곡선 대 곡선 검증 (Fig 11) — 우리보다 앞선 관행**: 시뮬 압밀곡선 **전체**를 실험 압밀곡선과 겹친다
    (우리 MPM 주력은 아직 Minnmann **단일점** 10 % @300 MPa).  `figure-read ≈`: RD 0.90 에서 두꺼운-껍질이
    얇은-껍질보다 **exp +34 %**(≈47 vs ≈35 MPa) · **sim +30 %**(0.75 vs 0.575 σ_y) = **상대 격차가 맞는다**.
    ⚠ 실험 압밀압 자체는 **≈35–50 MPa 급**으로 우리 300 MPa 의 **1/6–1/9** 이다 — 절대값 전이 금지.
    ⇒ 흡수 항목: **MPM 다압력 wallP–porosity 곡선**을 내어 frame[4] 교차검증을 점 → 곡선으로 승격
    (CLAUDE.md 미결 "MPM Heckel sweep pending" 과 동일).
  - ⚠ **전이 금지**: HPMCAS 고분자 **중공** 입자 · 시뮬은 **무차원**(E/σ_y = 100; 물리 MPa 는 실험 곡선에만) · **σ 전달물성 0건** ·
    실험 대조는 **정성**(입경/벽두께를 XRCT 단면에서 눈으로, 저자 명시 "by no means … statistical analysis";
    실험 d/w 20 은 시뮬 범위 2.5–12.5 **밖**).  **DEM 이 무너지는 RD 수치 문턱은 이 논문에 없다** — 숫자가 필요하면
    Varkey(<20 % porosity 미추구) 또는 우리 값(강체 구 floor ≈ 20 %)으로 대야 한다.
  - ★★ **"응력 수렴 ≠ 접촉면적 수렴" 의 정량 선례 (Fig 5, 우리가 렌더해 읽음)**: 같은 메시 스윕(600 → 3363
    요소/입자)에서 **Σ_y 는 ≲2 %(8입자)·≲5 %(520입자) 변화 = 사실상 무관**인데 **N.C.Area 는 4 s 에서
    −23 %(8입자)·−22 %(520입자), 1 s 에서 −43 % 로 단조 감소하고 plateau 가 없다** (`figure-read ≈`, TREND).
    ⇒ **면적형 관측량이 힘형보다 훨씬 늦게 수렴**한다 = 우리 SR-01 σ_e 격자 미수렴(CL-41: +12.3 → +14.4 →
    +15.5 %, 멱법칙 미성립)과 **같은 구조**.  SI 한 줄로 인용 가능.  ⚠ **우리 수치를 정당화하는 것이 아니다** —
    우리 값은 여전히 **하한 표기 필수**.
    ★ 그리고 **그 수렴의 비용**까지 있다 — Fig 3 안의 표(PDF 텍스트층에 없음): 8입자 모델 런타임
    **46.3 / 53.0 / 72.1 / 98.3 / 218.2 min** (600 / 1059 / **1650(생산)** / 1800 / 3363 요소),
    즉 **요소 5.6배 → 비용 4.7배**인데 **그래도 면적은 안 수렴한다**.
    ⚠ **저자들이 고른 "최적 1650" 은 수렴점이 아니라 1650↔1800 의 비단조 wiggle** 로 보인다 (3363 은 3.03배 비쌈).
  - ⚠ **이 논문 자체 결함(우리가 확인)**: 준정적 게이트 **KE/PE < 1 % 를 RD ≥ 0.6 에서만** 걸었는데 헤드라인
    "d/w 10 은 **RD 0.46–0.47** 에서 전면 항복" 이 **그 밖**이다 ·
    ★★ **재하율이 팔마다 다르다** — "5 초에 RD 0.9" 구동 + 질량 고정 ⇒ 초기 RD 양 끝(0.235/0.453)에서
    **펀치 속도 ≈2.87배 차**(derived), 하필 **가장 빠른 팔이 헤드라인(얇은 껍질) 팔**이다 ⇒ d/w 효과와
    재하율 효과가 **분리돼 있지 않다**.  ★ **이것이 정확히 우리 재하율 함정**(`vmax ∝ 침대 높이`, 2026-08-06)이고
    우리는 `--platen-mach` 로 고쳤다 ⇒ **이 축에서는 우리 규율이 문헌보다 앞선다**(Methods 에 쓸 수 있다) ·
    얇은 껍질 좌굴을 **두께방향 3 요소 C3D8R** 로 품 · 모델당 **1 실현**(산포 없음) · 점착 없어 배출 미계산 ·
    실험 분말에 **깨진 껍질 조각 다수**(Fig 10a–c) = 온전한 단일모드 구 가정과 어긋남 ·
    Table 1 `r1–12.5` 설명문 "d/w = **12**" 는 **질량보존 산술로 12.5 가 옳다**(우리 검증).
  - ★ **Varkey 와 짝으로 인용하면 층③ 논거가 양쪽에서 잠긴다**: Varkey = **DEM 쪽에서** "구는 타협 · <20 % porosity
    미추구" 자인 / Demirtas = **연속체 쪽에서** "DEM 은 변형된 표면을 보정 못 한다" 진술 + 형상변화 실증.

> 2026-11-12 추가 — `harthong2009_high_density_compaction_dem_voronoi_contact_law` [Harthong09] — 위 Demirtas 서론 목록의 [30] · 위 줄이 *"DEM 이 무너지는 RD 수치 문턱은 이 논문에 없다"* 고 적은 그 숫자를 준다 (납 강소성 · 마찰 없음 · 단분산 · 정수압): 독립 접촉 법칙 한계 ≈ 0.8 (문헌 요약 · Mesarovic–Fleck 2000 · Martin 2003 인용) · 단순 입방 격자 FE h/R 0.15 → ρ 0.66 [카드 산술] · 무작위 15 입자 0.85 · 새 법칙 ≈ 0.95 — '깨지는 밀도' 는 처음 충전 · 하중 경로와 한 묶음으로만 옮긴다.
> · Demirtas 의 *"require particular calibration methods, which increase the computational cost of DEM"* 중 **보정 (SC 격자 FE 곡선 맞춤 · 계수 함수 5) 은 있고 DEM 비용 수치는 없다** · FE 쪽 한계 = *"limited to assemblies of about a hundred particles"* (p.3358 · 검증 15 입자).
> · ★ 강체 구 접촉 판정이 옆 흐름이 만드는 2 차 접촉을 늦게 잡는다 (무작위 0.87 · 0.91 ↔ FE 0.80 · 0.83 · BCC 정수압은 기하상 ρ π/3 = 1.047 [카드 산술]) = 위 Demirtas Fig 9 '열린 접촉' 과 반대 방향 (생기는 쪽) 의 위상 사건 — 둘 다 강체 구 DEM 이 원리적으로 못 낸다.

- **★★★ 2026-09-03 — [Cronk26] "길이척도 없는 탄성 모델은 크기효과를 못 낸다" = frame[5] 의 교과서적 반례**
  (`papers/cronk2026_lis_positive_electrode_geometry_fem.md` §4·§5)
  - **그들 FEM 구성모델 전수**(SI Table S6/S7, 실물 확인): **선형탄성 + 등방 eigenstrain** 뿐이다 —
    `S = C:ε_el`, `C = C(E,ν)`, `ε_el = ε − ε_HS`, `ε_HS = β_H·M_m·C_Li`, 외부경계 **u = 0**.
    **항복응력 없음 · 경화 없음 · 소성 유동 없음 · 파괴/CZM 없음 · 접촉 없음 · 탄소상 물성 없음.**
    ⇒ 우리 층위 지도에서 **층 1·2·3 어디에도 없다** (Varkey 의 CONTACT 소성조차 없다).
  - ★★ **그런데 결론은 소성이다**: 본문이 cryo-FIB 로 *"the resulting stress on the SSE matrix causes it to
    **plastically deform** to accommodate particle expansion"* 이라고 적는다.  **관측은 소성, 모델은 탄성.**
    ⇒ 그들의 5 GPa 는 *"소성이 필요하다"* 의 증거이지 *"실제 응력"* 이 아니다 — 우리 MPM 이 메우는 반쪽을
    **저자 자신의 관측이 요구**하고 있다.
  - ★★★ **응력 크기는 미세구조가 아니라 (E, ν, ΔV) 가 정한다** `derived(ours)`:
    등방 eigenstrain 구형 개재물의 Eshelby 정확해에서 **계면 von Mises = E·ε\*/(1−ν)** 이고 **반경 a 에 무관**.
    | 케이스 | 부과 ΔV | ε\* = (1+ΔV)^{1/3}−1 | σ_vM(계면) |
    |---|---|---|---|
    | Micron | 71 % | 0.1957 | **6.15 GPa** |
    | Sub-micron | 75 % | 0.2051 | **6.44 GPa** |
    보고된 *"beyond 5 GPa"* 와 히스토그램 꼬리 8 GPa 를 **해석적으로 재현**한다.
    ⇒ 그리고 **보고된 평균은 2.42 vs 2.40 GPa = 차이 0.8 % = 사실상 null 결과**(오차막대 0건, 3 침대인데 SD 미보고).
    ⇒ **Fig 5h 는 Fig 5b(비표면적)를 응력 단위로 다시 그린 것**에 가깝다 — FEM 이 새 물리를 더하지 않았다.
    ⇒ **진짜 크기효과에는 길이척도가 필요**하다: σ_y(소성역/R) · (K_IC/σ)² · cohesive law
    = **정확히 우리 MPM(J2) + A10 CZM(Bucci G_c 2.8±1.8 J m⁻²) 이 소유한 반쪽.**
  - **★ A10 축과의 정량 접점** `derived(ours)`: K_IC 0.3 MPa·m^½(Fan 2026 §3.5 밴드 중앙)에서
    임계 결함크기 **a_c ≈ K_IC²/(πσ²) = 0.8 nm @ 6 GPa · 5 nm @ 2.4 GPa** ⇒ **원자 수준 결함만 있어도 균열**
    = 그들의 탄성 해가 물리적으로 유지될 수 없다는 **독립 증거**.  본문의 *"near the shear modulus of LPSCl"*
    도 정확히는 **꼬리에만** 해당한다 — Deng 2016 **G(LPSCl)=8.1 GPa** 대비 평균 2.4 는 **30 %** 일 뿐이다.
  - **★★ LPSCl 탄성 3자 합의 + ν=0.3 함정의 외부 사례**
    | 출처 | E | ν | G | K / B₀ |
    |---|---|---|---|---|
    | Cronk FEM Table S6 | **22 GPa** | **0.3** | **8.462** | **18.333** |
    | Deng 2016 (그들이 인용한 ref 57) | 22.1 | **0.37** | 8.1 | 28.7 |
    | 우리 DFT relaxed-ion | 22.06 | 0.360 | 8.11 | **B₀ 26.23** |
    **E 는 0.3 % 이내 3자 일치 · G 는 +4.3~4.5 % · K 만 −30~−36 %.**  원인은 ν=0.3 이고, 그들이 전단계수
    근거로 인용한 **바로 그 Deng 이 ν=0.37** 이다 ⇒ **자기 참조와 불일치**.
    ⚠ 이것은 CLAUDE.md 가 우리 SDCP Methods SI 에 대해 적어 둔 함정과 **같은 것**(ν≈0.3 → K≈20 이 B₀ 26.23 과 24 % 어긋남)
    ⇒ **"물성 행은 DFT 쌍 (B₀ 26.23, ν 0.360, μ 8.11), ν 0.3 은 DEM 접촉 설정에만" 규율의 외부 근거.**
    ★ 공정하게: 등방팽창 개재물의 von Mises 는 **전단이 지배**하므로 ν 를 0.37 로 고쳐도 **+12 % 수준** —
    K 오차는 정수압 항에 남고 그들 헤드라인은 크게 안 흔들린다.
  - **★★ 부피 상쇄(volume-change offsetting) — 우리 축에 없던 새 설계 자유도**
    cryo-FIB: S 양극 **26 → 32 µm (+23 %)**, 리튬화 용량 1.22 mAh ⇒ **4.9 µm mAh⁻¹**.
    `derived(ours)` Li 금속 스트리핑은 **4.85 µm mAh⁻¹ cm²**(ρ 0.534 g cm⁻³, 3861 mAh g⁻¹)
    ⇒ **1 % 이내 일치** = 상쇄가 우연이 아니라 **화학량론적으로 거의 정확**하다.
    Li₂S 는 반대로 탈리튬 시 **45 → 26 µm (−42 %) + 컬럼형 균열**(단면·표면) ⇒ **역학적으로 불리**.
    ⇒ 우리 플래튼/스택압 축에 **"양극 팽창으로 음극 수축을 상쇄한다"** 는 축을 추가할 근거.
  - **★ 이식 가능한 것 하나 — eigenstrain 소스항** (`U1`, §F 참조):
    트릭 자체(COMSOL "Hygroscopic Swelling" 로 리튬화 팽창을 등방 eigenstrain 으로 부과)는 새롭지 않고
    우리 MPM 에는 `F = F_el·(1+ε\*)I` 곱분해 한 줄이다.  **β_H 값은 이식 불가**(ε_HS = β_H·M_m·C_Li 인데
    **C_Li 가 논문에 없다**) — 이식되는 것은 **목표 부피변형률 71 % / 75 %**(Fig S32) 뿐이다.
    ⚠ Fig S32 의 Bulk 는 **그림 63 % ↔ Source Data XLSX 93 %** 불일치(이용률 95/90/80 과 정합하는 것은 63).


- **★★ [Lee25-EES] Kwon-Hyung Lee 2025 (EES 18, 8446) — *조성 0 변화 · 공정만 변화* 로 역학이 3배 바뀐다
  (우리 역학 축에 없는 자유도) + 연성/파단 정성 앵커**
  (digest `papers/lee2025_dual_fibrous_ptfe_dry_electrode.md` §4 · §8; ⚠ **액체계 LIB**, 황화물 SE 0회)
  - **실측 (전부 stated, 같은 90:3:7 조성 · 같은 두께 180 µm · 같은 porosity 27 %)**:
    | | SDE (1단 3 wt%) | **DDE** (1+2 wt% 분할) | 배수 |
    |---|---|---|---|
    | 인장강도 | 0.47 N mm⁻² | **1.39** | **3.0×** |
    | "yield strain"(=최대하중 변형률) | 0.35 % | **0.70 %** | 2.0× |
    | 응집력 (180° peel) | 1.16 mN mm⁻¹ | **3.32** | 2.9× |
    | 엣지 거칠기 (L_p−L)/L | 0.79 | **0.17** | 4.6× ↓ |
    | DMC 7일 침지 두께변화 | +3.82 % (부분 파단) | **+2.47 %** | — |
    | kneader 최대 토크 (10 rpm) | 52.1 N m | **56.3** | 1.08× |
    🧮 **DERIVED (Fig 4c digitized, TREND only)**: 시컨트 탄성률 σ_max/ε_max = SDE **≈0.13 GPa** ·
    DDE **≈0.20 GPa**.  ⚠ **면내 인장**이라 우리 E_eff(**압축 접촉강성**) 나 `wang2026` AFM 압입(1.26–3.06 GPa)과
    **같은 양이 아니다** — "일치/불일치" 표현 금지, 좌표로만.
  - ★★ **이 자유도가 우리에게 없다**: 조성·porosity·두께가 전부 같은데 **바인더 투입 스케줄**만으로 역학이
    2–4.6배 움직인다.  우리 MPM 은 SE 소성유동을, DEM 은 접촉망을 다루지만 **바인더 망의 위상(topology)이
    역학을 지배하는 이 축**은 어느 쪽에도 없다.  ⇒ §F-P4 에 등재 (훅만, 값 금지 §F1).
  - ★ **SAICAS = 깊이-분해 역학** (블레이드 10 µm/s 수평 · 1 µm/s 수직): ≤50 µm 는 SDE≈DDE, **50–180 µm 에서
    SDE 의 F_h 가 낮다(=응집 열세)**, **>180 µm(=전극 두께 통과) 에서 SDE 급락(=접착 열세)**.
    ⇒ **"응집(cohesion) ↔ 접착(adhesion)" 을 한 측정에서 분리**하는 프로토콜 — 우리 A10 접촉원장이 노리는 자리의
    실험 대응물이다 (우리는 계산으로 f_broken/A_rel 을 내지만 대조할 깊이-분해 실측이 없었다).
  - ★ **연성/파단 정성 앵커 (동영상 2편, 판독 완료)**: `…g2_suppl.mp4` = **Video S1 = SDE** — 들린 재료가
    **곧고 뻣뻣한 조각으로 연달아 부러진다** · `…g3_suppl.mp4` = **Video S2 = DDE** — **끊기지 않고 한 리본으로
    말린다**.  (판정 근거: RSC 부록 번호 + Fig S9b "Straight posture" / S9c "Flexible coil" 주석 스냅샷과 형태 일치.
    원본이 240×180 저화질·고노이즈라 **시간축 median → 그레이 → 샤프닝** 으로 복원해 읽었다.)
    ⚠⚠ **압밀 동영상이 아니다** — 완성 전극의 **절삭 시험**이다.  우리 DEM/MPM 압밀의 실시간 대응물로 인용 금지.
    쓸 수 있는 자리는 **취성↔연성 전이**(우리 Auerbach fracture · A10 CZM)뿐이고 그것도 **정성**이다
    (스케일·힘 축 없음).
  - ★ **사후 단면 (Fig 6a,b · S19, 이온밀링, 50 cyc)**: SDE 는 **입자 균열(빨간 화살표)** 과
    **AM 이 PTFE-CB 도메인에서 고립(노란 화살표)** 이 다수, DDE 는 거의 없다 (stated 캡션).
    ⇒ **"접촉 상실" 의 실사진** — 우리 CZM/접촉원장 표적이 실재한다는 두 번째 증거 (`wang2026` ⑥ 과 같은 계열,
    단 이쪽은 **SEM 에서 보인다**).
  - ⛔ **역학 축으로 못 쓰는 것**: 압축 시험 0 · 다압력 0 · 롤프레스 압력 미기재 · 응력–변형 원자료 미공개
    (Fig 4c 는 3회 중 **중앙값 곡선** 1개만) · 파괴인성/K_IC 0.

- ★ **2026-09-25 추가 — [Endo01VGCF] VGCF 단섬유 인장탄성률 ≈ 10² GPa (개략 영역) — 우리 E_VGCF 10 GPa 는 `Assumed` 유지, 문헌값은 민감도 시험 범위 밖**
  (`papers/endo2001_vgcf_basic_properties_battery_applications.md` §3-4 · §3-6)
  - **figure-read**: Fig. 6 (Ref. [12] 탄소섬유 분류 지도 위 s-VGCF 사각형) = 인장탄성률 **≈ 110–310 GPa** · 인장강도 ≈ 1.2–3.0 GPa — 탄화+흑연화를 **한 상자**로 묶었고
    탄성률 측정법·개수는 **본문에 없다** (측정점 아님).  Fig. 5 측정점: 흑연화 s-VGCF 21 개, 직경 0.11–0.84 µm → 인장강도 **≈ 0.5–2.1 GPa** (가늘수록 강함).
  - **우리**: MPM 섬유 재료점 E_VGCF **10 GPa** (`Assumed`, CL-42 `ADD_E_SET`) = 영역의 **1/11–1/31**.  09-25 민감도 1 / 10 / 100 GPa = **h0**
    (Δε 0.18 %p · Δσ_e ≤ 0.25 %; 1→10 GPa +0.14 %p · 10→100 GPa +0.04 %p 로 체감) — **문헌 영역(110 GPa 부터)은 시험 범위 밖** ⇒ 각주에 넣으면 *"above the tested range"* 필수, >100 GPa 는 미시험 외삽.
  - **복원율(Fig. 9b)**: 섬유 매트의 스프링백 서열 흑연화 s-VGCF > 탄화 ≫ 기존 탄소섬유 — ⚠ 정의식이 본문과 캡션에서 **서로 역수**라 **서열만** 쓴다.  우리 압밀 모델에 대응 양 없음 (훅만, 값 금지).

- ★ **2026-09-26 추가 — [Lawrence08] 개별 VGCNF 굽힘 탄성률 6–207 GPa (17 가닥, 형태와 짝) — 우리 E_VGCF 10 GPa 의 "출처" 가 아니라 민감도 창(1–100 GPa)이 실측 산포의 14/17 을 덮는다는 근거**
  (`papers/lawrence2008_single_vgcnf_elastic_modulus_morphology.md` §0 · §3 · §7)
  - **stated**: Pyrograf III (등급 · 열처리 미기재, 형태는 비열처리 원추형과 일치 = 추론) 17 가닥, AFM 3점 굽힘 · FIB Pt 양단고정 · 중공 단면 · Eq. 1 F = 192EIδ/L³ → **6–207 GPa**, 중앙값 55 (DERIVED).
    10 GPa 근처(5–20)는 **3 가닥** (6 · 13 · 20 GPa) — 전부 D ≥ 260 nm, 형태를 잰 둘은 외벽 10 nm · 속 넓음.  **D ≤ 200 nm 9 가닥 = 23–207 GPa** (10 GPa 는 전부보다 낮다).
  - 저자 해석: 낮은 값 = 얇은 외벽에 벽 전체 단면을 가정한 결과 (*"the correct value of E for the load bearing parts … will be much larger"*) + t > 80 nm 의 ~25 GPa 평탄역.
    외벽 단독 재계산 **E′ ≈ 23–234 GPa** (Fig. 6b figure-read; 식 E′ = E·(D⁴−d⁴)/[D⁴−(d+2t_in)⁴] 로 14 점 재현 = 우리 재구성) ⇒ 그 해석에서는 **10 GPa 근처 섬유 0**.
  - **판정**: 표 출처 칸 *"10 GPa · Ref. [Lawrence]"* **불가** · `Assumed` + 각주 범위 참조 **조건부 가능** (문안 = 카드 §0-3).  *"> 100 GPa 미시험 외삽"* 한정어는 그대로 (창 밖: 105 · 160 · 207 + 흑연화 ≈ 10² GPa [Endo01VGCF]).
  - ⚠ 겉보기 **굽힘** 탄성률 (양단고정 · 벽 균질 가정 · k 공칭값 · 표의 ± 는 반복성뿐) — 인장탄성률(Endo Fig. 6) 과 같은 양이 아니다.  낮은 값일수록 과소평가 쪽 오차(지지 유연성 · 국부 변형)가 의심된다.

> 2026-10-13 추가 — `lee2026_unveiling_ptfe_dry_electrode_digital_twin` — PTFE 건식 혼합이 LPSCl 을 부숴 NCM 위에 100–500 nm 막으로 문지른다 (S3 주석 중앙 229 nm) = 형상 소성 + 파쇄 + 혼합 전단 — DEM 강체 구로 불가 · MPM 압밀에도 혼합 전단 없음 (카드 §4-7).
> 2026-10-13 추가 — `li2026_electrochemomechanical_coupling_asslmb_review` — 표 3 의 LPSCl E 4.7 GPa = 13 % 다공 펠릿 벌크값 · 인용 번호 +7 어긋남 → E_SE 입력 금지.  DEM 언급 0.  복합양극 기계 문헌 지도로만 쓴다.
> 2026-12-18 추가 — `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` — 화학-기계 결합 서술 리뷰 (새 데이터 0 · DEM · FEM 계산 0 · 값 없음).  주는 것은 어휘 · 틀: 복합양극 = *"granular assemblies"* · 공칭 압력 ≠ 국부 접촉 상태 · 압력 = *"spatiotemporal boundary condition"* · 압력 이력 (냉간 · 캘린더 · 열간) → 다른 접촉망 · 잔류응력 [인쇄 p.34] · Table 1 이 contact ↔ constriction (실접촉 면적) ↔ composite cathode disconnection (활물질 고립) 을 나눈다 [p.24] · 복합양극 손상 지표 (균열 분율 · 두께 · 기공 · 굴곡도 · 퍼콜레이션 손실) [p.31].  DEM 언급 0 · 접촉 법칙 · 소성 · 2D/3D · 탈압 말 없음.  ⚠ 식 9 · 11 · 13 인용 어긋남 · Fig. 10 캡션 ↔ 패널 · 인용 번호 밀림 → 식 · 그림은 원 논문으로 간다.
> 2026-12-18 보강 — `li2026_chemomech_challenges_ssb_atomistic_to_macroscopic_review` — 더한 문장: *"optimizing pressure distribution is as important as optimizing its magnitude"* (p.28) · 치밀화 대 기공 맞바꿈 (*"excessive densification may remove deformation-accommodation space … excessive porosity … interrupt ionic and electronic percolation"* p.32) · 적층압 = 시간 의존 경계조건 · 정변위 압력 감쇠 (p.15).  그림 판독: Fig. 9(g) Li/집전체 접촉 면적 44 / 71 / 97 / 98 % at 2 / 5 / 10 / 20 MPa [판독 · 원 논문 Park 2025 미대조] — 포화 모양의 정성 예일 뿐 · 우리 SE/양극 압밀 접촉 면적과 숫자로 견주지 않는다.  카드의 Fig. 10 Shi 공극 이름표를 사이클 전 · 10 · 50 사이클 뒤로 고침.
> 2026-10-13 추가 — `kawaguchi2017_dry_coating_parametric_na2so4_model_se` · `nakamura2020_dry_coating_ncm_li3ps4_core_shell` — SE 껍질은 소성 변형 · 합체로 생기고 (낱알 → 연속), 게스트가 NCM 파쇄를 완충한다 — 우리 DEM · MPM 에는 둘 다 없다.
> 2026-10-13 추가 — `kawaguchi2023_doe_electrode_fabrication_dry_coated_ncm_lps` — 막자 혼합 Xs 0.1 에서 NCM 균열 · Xs 0.3 과 코팅에서는 균열 억제 (SEM 정성).
> 2026-11-16 추가 — `sakuda2011_pld_sulfide_se_coated_licoo2_composite_cathode` — SE 가 PLD 막 (≈1 wt%) 뿐인 LiCoO₂ 압분체 (360 MPa 냉간 · 450 사이클 뒤 FIB 단면 HAADF-STEM/EDX): *"the LiCoO2 particles were closely packed"* · *"the SE coating deposited on the LiCoO2 particles was connected"* · *"Some voids at the interfaces"* — 각진 입자가 면을 맞댄 단단한 입자 우세 충전 (기공 · 배위수 · 하중 측정 없음 · 2D 한 장) · 막 50–70 nm = 우리 MPM real_14 격자 dx 141 nm (CLAUDE.md) 의 0.35–0.50 칸 → 격자로 풀 수 없다 (막에 2 칸이면 입자 지름당 286–400 칸 [카드 산술]).

> 2026-10-13 추가 — `kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation` — PTFE 건식 쌍봉 NCA (1–3 + 8–10 µm) 캘린더링에서 큰 2차 입자 균열 (SEM 정성) · 선과립화로 억제 주장 — "과립이 응력 흡수" 는 힘 측정 0 · GIDE 가 더 다공 (0.333 vs 0.305) → 같은 밀도에서 DEM 힘 사슬 · Auerbach 로 가를 수 있는 가설 (논문에 DEM 없음).
> 2026-10-13 추가 — `kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode` — PTFE 를 Arruda–Boyce 계열 2D FEM 으로 두 세라믹 입자 사이에서 늘림 · '섬유화 · 막' 은 구성식이 아니라 응력–변형 위 사후 구간 (P_lm < 45 MPa) · 같은 PLP 에서 P_lm ∝ d^0.73 [카드 산술] 인데 길이척도 원천 미기재 = CL-64 부류 — 바인더 대변형 상은 우리 MPM (SE J2) 에도 없다.
> 2026-11-16 추가 — `han2024_fec_mitigates_ptfe_decomposition_dry_thick_graphite_anode` [Han24] — 건식 PTFE 흑연 음극 (96 : 1 : 3 · 92 µm · 1.55 g/cm³ · 액체 LIB) 을 1 사이클 돌린 뒤 같은 전극의 기계 상태가 전해질 첨가제 하나로 갈린다: 나노압입 (HM2000 · 조건 미기재) 경도 3.95 ↔ 1.33 MPa · 탄성률 54.60 ↔ 17.80 MPa · 탄성 회복 42.87 ↔ 50.42 % · SAICAS 0.223 ↔ 0.272 kN/m · 단면 두께 149 ↔ 109.3 µm (FEC 없음 ↔ 있음 · 처음 ≈92 µm) · 사이클 뒤 PTFE 섬유 굵어짐 (FEC 없음) — 바인더가 '반응 상' 이면 결착망 기계가 사이클 이력의 함수다 · 우리 DEM · MPM 에는 바인더 기계 상이 없다 (위 `kang2026_*` 줄과 같은 빈칸) · ⚠ 그림 4a 축 'nm' 은 표 MPa 와 10⁶ 배 어긋나 µm 로 읽어야 맞는다 [카드 산술: F/(26.43 h²) = 3.43 · 1.17 MPa ↔ 표 3.95 · 1.33] — 문헌 압입 곡선은 표 값과 단위 검산 뒤에만 쓴다 · 전극 국소 탄성률은 PTFE 초기 전단 탄성률 223.7 MPa (`kang2026_*` SI 표 1) 의 1/4–1/13 = 다공 망 응답 (frame [2] 방향 · 배수 전이 금지).
> 2026-11-22 추가 — `lee2025_pvp_ptfe_binary_binder_dry_thick_graphite_anode` [LeeJ25] — 같은 랩 · 같은 96 : 1 : 3 · 같은 VC 1 + FEC 10 wt% 전해질 · 같은 HM2000 인데 1 사이클 뒤 나노압입이 [Han24] 'FEC 있음' 과 재현 안 됨: 탄성률 75.00 ↔ 17.80 MPa (4.2 배) · 경도 4.21 ↔ 1.33 · 탄성 회복 21.30 ↔ 50.42 % — ICE 85.1 ↔ 87.2 % · 두께 112 ↔ 109.3 µm 는 거의 재현 [카드 산술] ⇒ 문헌의 전극 국소 압입 값은 같은 논문 안 상대 비교로만 (연화 배수 · 접촉 강성 근거로 옮기지 않는다) · 그 안에서는 PVP 0.5 wt% 로 탄성률 75.00 → 28.20 MPa · 회복 21.30 → 54.04 % · SAICAS 사이클 뒤 정규화 수평력 ≈0.46 → ≈0.99 [판독] · 두께 93 → 112 / 98 µm (+20.4 / +5.4 % [카드 산술]) · ⚠ 그림 3a 깊이 축 'nm' 도 µm 로 읽어야 표와 맞는다 (F/(26.43 h²) = 3.83–4.54 · 1.77–2.14 ↔ 표 4.21 · 2.02 MPa) = [Han24] · `kim2026_*` 와 같은 장비 그림의 같은 오기.
> 2026-10-27 추가 — `zhou2026_gyroid_structural_electrolyte_stiffness_ionic_tradeoff` — 선형 탄성 주기 균질화 (단위 변형 6 → C_eff) 로 설계 자이로이드의 이방 E · G · ν: 매끈한 시트 구조는 공극 20 % 에서도 Ē 0.599 (국소 n 1.1 → 2.0) ↔ 냉간압착 LPSCl 펠릿 (공극 13 %) E/E_dense ≈ 0.21 (`song2025_porous_argyrodite_modulus_fracture_toughness`) — 펠릿의 약함은 공극 부피보다 입자 목 쪽 (frame [2] 연화 정당화와 같은 방향 · 기하 다름 [추정]) · 이방 늘림에서 ν > 0.5 (1.43) 는 정치성 양수 = 오류 아님 [카드 산술].
> 2026-10-27 추가 — `wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn` — 액체 LIB NCM811 재구성 부피의 복셀 FE (복셀 면 공유 = 완전 결합 · CBD-기공 강성 ≈ 0 · 선형 탄성) 유효 체적탄성률 K ≈ 15–16 GPa = 치밀 NCM K 116.7 의 ≈0.13 · Hashin–Shtrikman 상한의 ≈0.27–0.32 · 창 안 국소 K ∝ φ_s^≈6 [판독 · 우리 산술] — 접촉 법칙이 없어 같은 기하의 접촉망보다 단단한 쪽 (STEP3 σ 의 CF 가지 `CL-81` 의 역학판) · 거친 재사상 (10³ · 20³) 이 K 를 2–3 배 키움 = 목이 굵어지는 격자 효과 (우리 d_h/dx 규칙과 같은 부류) · 값 이전 금지 (액체 LIB · 2 상 · 작은 변형).
> 2026-10-27 추가 — `wolf2026_extruder_vs_batch_mixing_core_shell_dry_sulfide_cathode` — 압출 100 °C 혼련에서 LPSCl 이 NCM 위에 납작하게 눌린 층 (SEM 입자 하나 · 정성) · 같은 배치 MF 는 8.7 µm NCM 은 입히고 3.8 µm 는 못 입힘 — 혼합 중 SE 형상 소성은 우리 MPM (압축만) · DEM (강체 구) 밖.
> 2026-11-06 추가 — `schmitt2026_chemomech_stability_dry_cathode_separator_sheets` — 저자 결론 *"long-term cyclability is determined more by chemomechanics than by electrolyte degradation"* 의 기계 근거는 간접 (단면 SEM: coated 시트 50 · 100 사이클 NCM 균열 · CAM–SE 분리 · 기공 합쳐짐 / 펠릿 사이클 뒤 SEM 없음 · 저자 인정 p.11) — PTFE 결속 역학은 우리 DEM · MPM 어디에도 없다 (Rint ② §1-1 '하지 않는 것') · 같은 분리막에서 양극만 바꾼 대조 (sheet-powder − powder-powder) 의 100 사이클 절대 용량은 세 조성 모두 시트 우위 (+13 · +29 · +17 mAh/g [판독]) 이나 유지율 % 는 uncoated 에서 반대 (79.9 vs 88.1 %) — 사이클 대조는 절대 용량 · 한 인자씩.
> 2026-11-06 추가 — `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` — 응력은 DEM 이 아니라 COMSOL 선형 탄성 (AM · SE · CBD) + AM 리튬 고유변형 (Koerver 2018 ΔV · 응력 의존 μ · E_eq 양방향 결합 · 측벽 고정 · 분리막 · CC 강체 · 적층압 68 MPa · DEM 접촉력 · 힘 사슬은 출력에서 제외) — 변형 제어 영역이라 σ ∝ E (우리 '하중 제어 → 응력 = 경계조건' 은 사이클 응력에 옮겨지지 않는다) · 탈리튬 끝 AM σ_h 접점 ≥3–4 GPa (색 포화 [판독]) · "WIP ↔ CUP 차 작다" = 공통 색 지도 한 장의 시각 판정 · 제조 잔류 응력 미전달 (기하만) · 물성 (E · ν) SI 미입수 · 정수압은 우리 MPM (K 25.5 GPa ≈ DFT B₀ · J2 는 정수압을 막지 않는다) 과 겹치는 유일한 응력 불변량 [추정] · 우리 MPM 은 AM = 강체라 AM 응력이 없다 (frame[5] 빈칸).

> ⭐ **2026-11-02 추가 — [Tovar26CS] 결합구 응집체 + 탄소성 가상결합 = "형상이 바뀌는 이산 입자계" 의 넷째 행 — 단 냉간분무 *충돌*이지 압밀이 아니다**
> (`papers/tovar2026_cold_spray_cathode_composite_dem_plastic_elastic_bond.md` §4-5 · §4-7 · §4-8 · §7 · §7b · §10 · §14; ⚠ NMC622 : PVDF : CB = LIB 조성 · 황화물 SE 0 · 처음 Journal Pre-proof → 2026-11-23 최종판 *Surf. Coat. Technol.* 541 (2026) 134102 대조 — 그림 · 표 · 식 · 숫자 같음)

| | 입자 SHAPE 가 바뀌나 | 무엇이 바뀌어서 | 변형 세기를 정하는 것 | 하위 자유도 |
|---|---|---|---|---|
| 우리 DEM (hooke/hysteresis) | ⛔ | — (δ 겹침 = 기하 프록시) | 연화 강성 E_eff 1.35 GPa | 없음 |
| [Xu23] (CGMD) | ✅ 2차입자 | 1차구 재배열 + 겹침 | JKR 수치 구속 (γ_intra ≈1000 J/m², derived) | 1차구 평균 62 개/입자 |
| **[Tovar26CS]** (BPM) | ✅ 응집체 — 단 NMC 는 "minimal" (저자) | 하위 **강체** 구 재배열 + 결합 굽힘·법선 **항복의 잔류각·잔류변위** | 결합 항복응력 σ0 (NMC 유효 9.3 MPa · α 1.2) + 격자 종류 (입자 FCC / 기판 단순입방) | Ø1 µm 구 2,499 개/입자 |
| 우리 MPM (J2, ν 0.49) | ✅ 연속체 | 부피보존 소성 유동 | σ_y 0.15 (2D) / 0.30 GPa (3D) | 격자 물질점 |

- ★ **우리 축에 닿는 곳 셋.** ① 이 절 제목의 한정이 하나 더 — *결합구 응집체면 문헌 DEM 도 입자 모양을 바꾼다*. 단 그 소성은 **격자 의존 이산 소성**이고 (저자: 조밀 결합 기판은 압흔이 안 생겨 단순입방 격자를 골랐다 = 조율 손잡이), 항복변형률이 4.7 × 10⁻⁵ (NMC · 우리 산수) 라 결합 상태 지도가 거의 전부 '소성' 으로 포화한다 — 저자 스스로 *"the particle yields but does not undergo substantial plastic behavior"*. ⇒ 소성 **표지** ≠ 소성 **양**. ② **비용** — 우리 SE 1 µm 입자를 하위 구 10²–10³ 개로 풀면 real_14 SE 32,832 개 → 3 × 10⁶–3 × 10⁷ 구 (우리 산수) = Giannis 2021 (`giannis2021_stress_based_multicontact_dem`, §C 위 "frame[5] 4중 확증") 이 적은 비용 장벽 그대로 ⇒ **MPM scaffold 커플링 (AM 골격 고정 + SE 만 MPM) 유지 근거 +1**. ③ **손잡이가 반대** — 그들은 강성을 실재값 (E_b = E_NMC 1.99 × 10¹¹ Pa) 으로 두고 **강도**를 복합체 유효값으로 낮춘다 (기공 붕괴 · 재배열 · 바인더 변형 · 계면 미끄럼을 α 1.2 · σ0 에 럼핑, stated); 우리 DEM 은 **강성**을 18× 연화. 같은 인식론 (빠진 기전을 유효 매개변수로 럼핑 — frame [2]), 다른 매개변수.
- ⛔ **옮기지 않는 것**: COR 값 · 기판 서열 · *"기판 항복응력 ≫ 영률"* (동적 충돌 소산의 결론 — 우리 MPM pure-SE 압밀 보정의 "영률이 주 손잡이" 와 문제가 다르다) · Hamaker 23.4 × 10⁻¹⁹ J (출처 미기재) · 표 σ0 (Al · Cu · W 는 유도 한계와 ×0.34 · ×0.63 · ×2.0 불일치 · SS316 E_b 2.00 × 10¹⁰ 오기 추정 — 우리 산수, 카드 §4-7).
- **frame [4] · [5]**: 실험 대조가 서열뿐 (속도 범위 겹침 · 각도 실험 4점 · 기판 서열에 Al 예외를 산화막으로 사후 설명 · 크레이터 실험 0) → 교차검증 상대 아님. DEM 을 **역학**(충돌·소산·증착)에 쓰고 수송 (σ) 은 0 — 우리 분업의 반대 방향 사용.
- 2026-11-23 최종판 대조 (카드 §14) — 위 ⛔ 줄의 *"기판 항복응력 ≫ 영률"* 은 카드의 강한 바꿔 쓰기였다: 원문 = *"primarily to the yield stress … and, to a lesser extent, the Young's modulus"* (p.8) · 초록 · 결론은 둘을 함께 *"dominate"* · SI p.7 *"yield stress is the dominant factor"* → '항복응력 (주) > 영률 (부)' 로 읽는다 (옮기지 않는다는 판단은 그대로).  더한 것 둘: ① 결합구 Δt 2.20 × 10⁻¹² s 로 준정적 압밀을 돌리면 판 1 µm 이동에 ≈4.5 × 10¹⁰ 걸음 [카드 산술 · 질량 · 시간 척도 조정 없음] — 위 ② 비용 장벽의 시간 축 판 ② 저자가 기판을 단순 정사각 격자로 고른 이유 (*"densely bonded substrates suppress local deformation and prevent realistic indentation"* p.6) = **격자 배위수가 거시 강성 손잡이** — 입자 안을 이산 요소로 풀 후보 (B · C′ · 다물체 MPM) 는 입자 하나 압축으로 거시 E · 항복부터 재는 U1 을 앞에 둔다 (카드 §7b · §8 ⑥).

> 2026-11-09 추가 — `cardenasbarrantes2020_rigid_deformable_mixture_compaction_nscd` — 층③ (입자 형상 변화) 에 닿는 **세 번째 길 = 입자마다 FE + 비정칙 접촉 (NSCD: Signorini 비관통 + Coulomb, 접촉 매개변수 μ 하나 · 접촉 강성 없음)** — 무른 원판이 다각형으로 펴지되 입자 경계 · 미끄럼 · 재배열이 끝까지 남는다 (그림 2).  ⛔ 2D · 초탄성 · 1500 입자 · 계산 비용 미기재.  우리 단일 속도장 MPM 과의 결정적 차이: **배위수 Z · 입자간 응력 σℓ · 접촉 길이 · 마찰 μ 의존은 입자 경계가 있어야 정의된다** — 지금 MPM (닿은 SE 융합) 에서는 정의조차 안 되므로 재설계 후보 A (움직이는 강체 AM 만) 로는 이 관측량을 못 얻고 A′ (다중 속도장) · B (NSCD+FE / MPFEM) 가 필요.  같은 그룹 2022 실험 (`cardenasbarrantes2022_soft_hard_grains_compaction_experiment_dic`) 은 입자 내부 평균 변형이 C_c ≈ 0.991 을 경계로 **밀도 지배 → 압력 지배 ("이산 → 연속체 같은 계")** 로 바뀜을 보인다 — 연속체로 출발하는 지금 MPM 은 그 앞쪽 구간을 원리적으로 못 담는다.

> ⭐⭐ **2026-11-09 추가 — [Nezamabadi22] (Comput. Part. Mech. 9(1) 45–52, 2022): 입자마다 자기 배경격자 + Contact Dynamics 로 "접촉을 푼 MPM" — 우리 MPM 에 없는 칸.**
> (`papers/nezamabadi2022_mpm_cd_plastic_particle_compaction.md` §0 · §8 · §9; ⚠ 2D 원판 · E 10 MPa · mm 급 — 값 전이 금지, 방법 · 무차원만)
> - **무엇**: 원판 300 개 (2D 평면변형) = 입자별 암시적 MPM (탄성 / von Mises 이선형 경화 σ_y 0.4 MPa · H 0 · 1 · 3 MPa) + 접촉은 공통 격자 위 **CD** (마찰 0) →
>   Φ 0.78 → 0.97–0.99.  **연화 없음 (E/σ_y = 25)**.
> - **층 지도 위치**: 층 (3) 자유형상 소성 = 우리 MPM 과 같은 층 + **접촉 (층 ①②) 을 따로 푼다** — 우리 단일 속도장 MPM 은 그 접촉이 없다 (닿으면 붙음).
> - **우리 "연화 불가피" 판정의 범위 축소**: 우리 막다른 길 (DPC · shear-jam · bulk-jam, `docs/mpm_dpc_cap_crosscheck.md`) 은 **단일 속도장 안의 구성식** 탐색이었다
>   → 정확한 문장 = *"단일 속도장 MPM 에서는 연화를 구성식으로 대체하지 못했다"*.  접촉을 푼 MPM 의 연화 필요성은 **미시험**.
> - **기전 가설 (우리 추론)**: 그들 식 (8) E_eff = E(1 − p/p_c)^1.2 · p_c ≃ 1 − Φc → 재밍 근처 p 0.17–0.18 에서 E_eff/E ≈ 1/9–1/15 — 우리 E 연화 (~1/16–1/18) 와 같은 자릿수.
>   결합된 (붙은) 골격에는 이 소멸이 없다 ⇒ 우리 연화 = 재밍 근처 유효계수 감소의 **상수 근사**일 수 있다 (다압력 · 제하로 전이 안 될 위험).
> - **수치 (digitized, 2D)**: Φ 0.95 에 σ = H0 1.11 · 탄성 1.53 MPa (= 2.8 · 3.8 σ_y) · σ = σ_y 에서 Φ ≈ 0.84 (재밍 + 0.04) · 소성/탄성 분기 0.35 MPa (= 0.875 σ_y, stated) ·
>   Z−Zc ∝ (Φ−Φc)^0.5 (rms ≈ 0.05) · 해석식은 소성 ±7 % (Φ 0.85–0.97), 탄성은 Φ 0.85 에서 −21 %.
> - **행동**: 2D 벤치마크 (같은 재료 · 단일 속도장 vs 입자별 장) 로 [DEM 우선 (수영)] 후보 A′ 를 판별 (코드 검증 · 보정 아님) · 판 속도는 **V/c_S** 로 등록
>   (그들 0.034 vs 우리 ≈ 0.21 — ν 0.49 면 c_P/c_S = 7.1).
> - ⚠ 우리 코드 판독 (이 논문 밖 · **11-09 정정**): `--sigma-y` 는 Hencky 편차 변형 노름 문턱 (‖dev ε_H‖ > σ_y/(2μ) · `scripts/mpm3d_compaction.py` 반환 사상) 이고, 응력은 fixed-corotated 다 (같은 파일 P2G 의 τ = 2μ(F−R)Fᵀ + λJ(J−1)I).  그래서 단축 항복응력은 재료 강성과 하중 부호에 따라 다르다 — σ_y 0.30 일 때 생산 연화 재료 (E 1.53 · ν 0.49) 는 압축 0.318 · 인장 0.454 GPa, 실제 강성 (E 22.06 · ν 0.36) 은 압축 0.363 · 인장 0.372 GPa [우리 산술 · 코드 식을 그대로 풂].  √(3/2)·σ_y = 0.367 GPa 는 작은 변형 극한일 뿐이다.  ⛔ 처음 판의 "단축 = √(3/2)·σ_y · 1.22 배 보정 · 메인 세션 대조 ✓" 는 응력 모형을 보지 않은 판독이라 철회.

> ⭐ **2026-11-09 추가 — [Nguyen17] (EPJ Web Conf. 140, 05013, 2017): 같은 그룹의 전신 — MPM-CD (탄성) vs BPM (강체 1차입자 응집체 · 소성), μ 0 / 0.5.**
> (`papers/nguyen2017_mpm_bpm_deformable_particle_compaction.md`; ⚠ 2D · 학회 4 쪽 · **Fig 2 ↔ Fig 3 범례 모순** — Fig 2 의 방법 귀속은 추정으로만)
> - **마찰은 2 차**: 입자별 접촉 MPM 에서 μ 0 ↔ 0.5 는 Φ(ε) 불변 · Z 만 0.2–0.3 (digitized).  ⇒ 우리 단일 속도장의 결함은 "마찰 부재" 보다 **"붙음 (분리 불가 + 결합)"**
>   일 가능성 (가설) — A′ 설계에서 마찰 보정은 후순위.
> - **절대 Z (2D)**: 응력 시작 ε ≈ 0.08 → Z ≈ 3 · Φ0 0.8 → Z ≈ 3.7–4.5 (≈ 2D 무마찰 등정 4 — 우리 해석) · 최대 5.2–5.5.  ⇒ Z(Φ) 지수 분석 전 **재밍 정의 고정** (결과 전 등록).
> - **Φ(ε) 는 방법을 못 가른다**: 벽 변위 제어 + 입자 부피 보존이면 Φ ≈ Φ′0 e^ε 는 질량 보존 산술 — 우리 `CDX-16` (scaffold 기공률 일치 ≠ 독립 정보) 과 같은 함정.
>   판별 관측량 = σ(Φ) · Z(Φ) · 제하 되돌아옴.
> - **BPM (DEM 틀의 변형 입자) 기각 근거 셋**: 문턱 = F0/⟨a0⟩ (수치 매개변수) · 1차입자 자유 회전 → 입자 간 마찰 미동원 · Φ ≈ 0.93 에서 응집체 내부 공극 오염 (+ 입자당 ≥ 200 1차입자).
> - **제하 (카드 간 종합 · 우리 추론)**: BPM 소성 입자 회복 ≈ 0.008–0.009 (입자 수준) + `pycompact2025` 의 P → 0 기공 반등 · 접촉 틈 → 집합체 되돌아옴의 주역이
>   접촉 열림이면 **단일 속도장 MPM 은 제하를 원리적으로 과소평가**한다.

> 2026-12-27 추가 — `nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction` [Nezamabadi24] (S. Nezamabadi · F. Radjai, *Granular Matter* 26, 67 (2024) · DOI 10.1007/s10035-024-01438-y · 위 [Nezamabadi22] 의 다음 논문) — **후보 A′ 의 뼈대: 접촉을 공통 격자 마디가 아니라 겉면 물질점끼리 걸고 (접촉 강성 없음 · 매개변수는 마찰계수 하나), 알갱이마다 처음 배치의 격자를 둔다 (양해법 총 라그랑주) — ⚠ 2D 탄성 원판 400 개를 누르는 계산뿐 · 소성 · 탈압 · 3D · 단단한 입자와 섞임 · 부착의 계산 0.**
> · 원문 [p.3–5]: 겉면 물질점 = 지름이 물질점 평균 간격 Δr 인 단단한 원판 · 법선 = 이웃한 겉면 점 둘을 이은 선에 수직 · 멀어지면 (상대 법선 속도 > 0) 힘 0 · 모든 짝을 함께 반복해 푼 뒤 힘을 각자의 격자로 되돌림.  틈의 식 · 짝을 고르는 거리 · 반복의 수렴 기준은 원문에 없다.
> · **정확도는 이 논문으로 모른다** [Fig. 5 판독 · 카드 산술]: 저자가 "Hertz analysis" 의 예측이라며 견준 식은 직선 F = (π/4)E*d 이고 (F 단위 길이당 힘 · d 원판 중심의 이동 · E* = E/(1−ν²)), 2D 탄성 (평면변형 · 작은 변형) 의 해 d = F/(πE*)[2 ln(4R/a) − 1] (R 반지름 · a 접촉 반폭) 는 그 0.58–0.79 배다 (2d/지름 0.01–0.048 · 원문은 이 시험을 "plane stress" 라 적음 · 그러면 0.46–0.63 배).  접촉 시험은 지름당 물질점 50–80 개, 압밀은 13–20 개로 했다.
> · 우리 값과 견준 줄 [카드 산술]: 우리 SE (지름 ≈7 칸 · 방향당 물질점 2) 는 지름당 약 14 개라 이 압밀의 거친 쪽 끝이고, 판 속도 ÷ 횡파 속도는 그들 0.022 ↔ 우리 ≈0.21 이다.  그 느린 속도에서도 재밍 뒤 알갱이 평균 변위의 진동 주기가 탄성파 왕복 시간의 0.68–1.17 배 (마흔한 구간 중 하나만 1.47) 라 저자의 "재배열" 과 관성을 가를 수 없다.
> · 우리 쪽: **단계 1** — 격자가 알갱이만 덮으면 되므로 SE 마다 격자를 나눠도 마디 수가 지금 격자 한 장과 비슷하다 (카드 §10-5 의 어림 · 원문은 메모리를 말하지 않음) · U1 (정답은 위 로그 식) → 두 블록을 닫았다 여는 시험 (U4) → U2 → 소성 원판 (겉면 점 간격이 2Δr 로 늘면 고정 지름 원판 사이로 상대가 통과하므로 먼저 고칠 곳 [카드 산술]) → 단계 3.
> · ⛔ "Hertz 해로 검증된 MPM 접촉" 으로 인용하지 않는다 · ⛔ σ–Φ (σ 세로 응력 · Φ 변형된 뒤의 2D 넓이 분율) 를 검증 표적으로 쓰지 않는다: 마찰 0 의 같은 Φ 에서 σ/E 가 [Nezamabadi22] 탄성의 0.36–0.64 배, `cantor2020_…` (비압축 · 등방 압축 · 원판당 삼각형 92 개라 제 수렴값보다 뻣뻣할 수 있음) 의 0.41–0.46 배다 [판독끼리 · 카드 산술].  앞 논문의 재밍점 응력을 빼면 0.45–0.70 배다.  원판 하나 (지름당 물질점 50–80 개) 의 힘은 위 로그 해보다 뻣뻣한데 (해상도를 끝까지 늘린 값도 1.27–1.69 배), 묶음 (18 개) 은 이 두 계산보다 무르다: 하중 방식 · 해상도 · 접촉을 거는 법이 함께 달라 까닭을 가를 수 없다 · ⛔ 압밀식 둘은 예측이 아니라 같은 곡선에 맞춘 값이다 · ⛔ "암시적보다 싸다" 는 견준 자료가 없다 (p.12).

> ⭐⭐ **2026-11-09 추가 — [Bardenhagen00] (Comput. Methods Appl. Mech. Engrg. 187, 529–541, 2000): MPM 다물체 마찰 접촉의 원전 — 우리 단일 속도장 MPM 은 이 논문의 "접촉 알고리즘을 넣기 전" 기준선이다.**
> (`papers/bardenhagen2000_mpm_granular_multibody_frictional_contact.md` §0 · §4-2 · §9 · §10; ⚠ 2D · **압밀 없음** (경사면 원판 + 원판 369 개 전단) · HMX 근사 · 고무 원판 — 값 전이 금지, 알고리즘 · 해상도 규칙 · 정성 결론만)
> - **무엇**: 알갱이마다 격자 속도장 v_i^g 와 그 질량 가중 평균인 질량중심 속도장 v_i.  두 장이 다른 노드 = 접촉; 다가오면 [(v_i^g − v_i)·n_i^g > 0] 법선 성분을 v_i 의 것으로, 접선은 Coulomb (μ′ = min(μ, 붙임 비)); 멀어지면 자유 분리 — 식 (23) 한 줄 · 짝 탐색 · 반복 없음 · 알갱이 수에 선형.
> - **우리 MPM 의 자리**: §2 원문 *"Because the velocity field is single-valued, interpenetration of material is precluded, and also no-slip contact between impinging bodies is automatic"* = 우리 `grid_v` 하나 (붙음 · 분리 판정 없음).  Fig 6 (75 % 전단): no slip = 큰 소성 변형 + 큰 공극 · 마찰 미끄럼 (μ 0.3) = 구름 · 미끄럼, 소성 적음.
> - **우리 "연화 불가피" 판정의 범위**: DPC cap · shear-jam · bulk-jam 막다른 길 (`docs/mpm_dpc_cap_crosscheck.md`) 은 **단일 속도장 안의 구성식** 탐색 → 빠진 것이 **접촉 자유도**일 수 있다 (가설 — 이 논문은 전단이지 압밀이 아니다).  stage B 의 [Nezamabadi22] (입자별 격자 + CD 로 압밀 · 연화 없음) 와 같은 방향.
> - **3D 규모 산술 (우리, 논문 밖)**: 알갱이별 장을 통째로 두면 real_14 (SE 씨앗 32,832 · ≥ 384³ 노드 · f32 장당 ≈ 0.91 GB) 에서 ≈ 30 TB → '색칠' 장 (같은 노드를 공유하지 않는 알갱이끼리 한 장) · 노드당 희소 슬롯이 후보 A′ 의 첫 설계 결정.
> - **해상도**: 지름당 ≈ 8 요소면 접촉력 해상 · 4 요소는 내부 응력 · 구름에 부족 (Fig 4: 16 요소 ≈ 해석해) — 우리 SE 1 µm 는 dx 0.141 µm (n_grid 384) 에서 ≈ 7 셀.
> - **우리 코드 판독 (논문 밖, `scripts/mpm3d_compaction.py` 2985–3003 행)**: AM 노드 = 속도 0 (붙음) · 바닥 / 옆벽 = 법선만 막음 (마찰 0) · 판 = 판 위 노드 법선 속도를 판 속도로 양방향 고정 → 식 (23) 을 강체 (AM · 벽) 에 바로 쓰는 것이 장 추가 없는 **A′-0** (다이 벽 마찰 · AM–SE 미끄럼 · 판 분리).

> ⭐⭐ **2026-11-09 추가 — [Bardenhagen01] (CMES vol. 2, no. 4, 509–522, 2001): 개정판 — 수직 견인력 기반 분리 판정 (제하에 필요) + 격자 붕괴 안정화 γ.**
> (`papers/bardenhagen2001_mpm_improved_contact_granular_stress_waves.md` §3 · §5 · §10 · §11; ⚠ **압밀 없음** · 고무 같은 구 1 개 (경사면 · backspin) + Plexiglas 원판 ≤ 5 개 동적 응력파 · 실험 대조는 정성)
> - **바뀐 것**: ① 접촉 노드의 t_n = n·σ·n 이 압축 (< 0) 이면 마찰 접촉 유지, 아니면 자유 분리 — 운동학 판정은 되튈 때 "경계 즉시 제거" 꼴이라 마찰 없는 충돌에서 에너지가 약간 늘었다 (개정판은 약간 소산) · ② 접촉 속도 보정이 한 걸음에 셀을 무너뜨리지 않게 ε̇_max Δt < γ (γ = 0.5 · 0.5 미만이면 침투) · 물체별 운동량 꼴 v^α = p^α/m^α · 분석은 접촉 노드당 물체 ≤ 2 로 한정 (N > 2 에선 일부 성질 불성립).
> - **우리 AM–SE 제하에 대한 경고 (원문)**: 이종 재료는 같은 늘림에 다른 견인력을 내 접촉 노드에서 견인력 평형이 안 맞고, 소성 같은 영구 변형이면 분리 시점이 어긋날 수 있다 → A′ 의 스프링백 · 접촉 열림 값은 **이종 · 소성 계면 단위 시험** (강체 구 + J2 블록 가압-제하 ↔ FE) 뒤에만 보고.
> - **인쇄 함정 (우리 판독)**: 식 (22) 'max' → 'min' (본문 "필요할 때 줄인다" · "γ < 0.5 면 침투" 와 맞추려면) · 식 (19) 둘째 등호 부호 · t = ω × n (2000 판 n × ω̂ 와 곱 순서 반대).
> - **실험 대조**: 접촉 조건이 하중 경로 · 응력파 전달 속도를 바꾼다 (지그재그 미끄럼 μ 0.5 ↔ 접착 μ ∞) — 시뮬/실험 프레임 시간비 0.84 (한 줄) · 0.57 (미끄럼) · 0.86 (접착) (우리 산술; 저자는 재료 ν 로 설명) — 우리 MPM 은 '접착' 체제 (게다가 분리 판정 없음).

> 2026-12-24 추가 — `nairn2018_mpm_generalized_contact_adhesion_frictional_heating` [Nairn18] (J. A. Nairn · S. G. Bardenhagen · G. D. Smith, *Comput. Part. Mech.* 5, 285–296 (2018) · DOI 10.1007/s40571-017-0168-1) — **MPM 접촉에 부착을 넣는 식: 전단 S_a · 인장 N_a (둘 다 응력) + 노드 접촉 넓이 — ⚠ 2D 블록 · PBX · 가루 압밀 0 · 탈압 0 · 인장 부착은 식만 (시험 없음) · DEM 0.**
> · 원문 [인쇄 p.3–5 · p.7]: 두 물질을 완전히 붙이는 운동량을 먼저 구해 마찰 법칙이 허용하는 만큼 자른다 · 닿음 = Δv·n̂ < 0 그리고 δ_n < 0 (평균 위치 차 − 0.8h⊥) · 법선은 영역 기울기에서 두 물질에 하나 · S = S_a + μN · 떨어진 면은 (S_stick/S_a)² + (N/N_a)² > 1 이면 놓는다 · A_c = t√(2Ω_i·min(Ω_a, Ω_b))/h⊥ · 상대가 강체면 v^c = 벽 속도, m_red = m_a · 이력이 없어 떼어도 다시 붙는다.
> · 원문 [판독 `Fig. 3 · 5 · 9`]: 부착 블록 (S_a = 0.3N) 의 마찰력은 0.50–0.53 → 13 ms 뒤 0.43 F_n (F_n = 누르는 힘 · 넣은 값 0.50 · 속도와 마찰 일에서 되짚음 [카드 산술]) ↔ Coulomb 은 강체 해와 속도 0.1 % 안 · PBX 의 마찰 일은 가속도 항을 넣은 식으로도 시간 간격 계수 0.02 에서 +7 %, 0.2 에서 +123 % (가장 작은 계수 0.002 에서 나온 값에 견준 차).
> · 카드 산술 (우리 값과 견준 줄): 이 넓이 식을 우리 이산화 (2차 B-spline · 방향당 물질점 2) 로 모으면 격자에 나란한 면에서 참 넓이의 1.19 배 (1.12–1.35), 기운 면에서 1.26 배가 나온다.  틈 식의 0.8 은 넓이가 가장 큰 노드를 기준으로 우리 무게면 0.88 이고 (옆 노드까지 넓이로 가중하면 0.95 → 수 하나로는 모두 맞지 않는다), 0.8 을 그대로 쓰면 0.07–0.26 셀 = 0.010–0.037 µm (dx 0.141 µm) 겹쳐야 첫 노드가 켜진다 ↔ uGIMP 무게면 넓이는 나란한 면에서 1.00 배, 기운 면에서 1.07–1.09 배이고 0.8 자리에 맞는 수는 0.78 (가중하면 0.83) 이다.  우리 한 속도장은 이 식의 S_a = N_a = ∞ 이고, 바닥 · 옆벽은 둘 다 0, 판은 법선만 ∞ 다 [카드 해석].
> · 우리 쪽: 후보 A′-0 (판 · 벽부터 — 강체 평면이면 속도장도 넓이 식도 더 필요 없다) · 단계 3 (S_a · N_a 를 0 ↔ ∞ 로 훑어 누르는 힘이 붙음의 세기에 얼마나 매이는지 봄) · U0 (∞ 면 한 속도장과 같아야 한다) · 단계 1 (물질 하나에 노드당 실수 14 개 → 위 [Bardenhagen00] 줄의 장당 ≈0.91 GB 가 ≈3.2 GB [카드 산술]) · 단계 6 · U4 (우리 판 Mach (V/c_P) 0.01 로 갑자기 떼면 262 MPa 의 응력파가 생겨 MPa 급 N_a 를 덮는다 → V/c_P ≪ N_a/M · M = 우리 SE 의 종파 탄성률 26 GPa [카드 산술]).  믹서 SJKR 의 CED (J/m³ = Pa) 와 N_a 는 단위와 꼴 (응력 × 넓이) 이 같지만 뜻이 다르다: 닿아 있는 내내 당기는 힘 ↔ 놓을지 가르는 문턱 [카드 해석].
> · ⛔ '검증된 MPM 점착' 으로 인용하지 않는다 (인장 부착 시험 0 · 알갱이 사이 부착 계산 0) · ⛔ 인쇄된 식 8 · 10 · 23 · 28 · 54 를 그대로 코딩하지 않는다 (오식 · 카드 §14) · ⛔ v½ 0.05 m/s 와 S_a = 0.3N 을 물성으로 옮기지 않는다 · ⛔ 평균 위치 차 − 0.8h⊥ 를 이 논문이 시험한 틈 식으로 인용하지 않는다 (PBX 는 처음 자리에서 움직인 양의 차로 재는 변위식을 썼고 블록에 쓴 식은 적지 않았다 · 식의 출처로 든 Nairn 2013 은 아직 카드 없음 · 변위식은 처음부터 닿아 있는 면에만 쓰므로 떨어져 있던 가루에는 위치식을 써야 하고, 우리가 먼저 시험한다 [카드 해석] · 카드 §14-13) · ⛔ S_a · N_a 를 기공에 함께 맞추지 않는다 (조건 R5).

> ⭐⭐⭐ **2026-11-10 추가 — [Hu18] (ACM Trans. Graph. 37(4), Article 150, 2018): 우리 MPM 이산화 (MLS-MPM) 의 원전 + CPIC — "한 칸 = 속도 하나" 를 강체 표면에 한해 넘는 법.**
> (`papers/hu2018_mls_mpm_cpic_two_way_rigid_coupling.md` §0 · §3 · §4 · §8 · §9 · §10; ⚠ 컴퓨터 그래픽스 · 젤 / 치즈 / 모래 / 물 (단위 미인쇄) · **압밀 · 탈압 · DEM 언급 없음** · 정량 검증 = 에너지 곡선 2 개 (두 이산화끼리) — 값 전이 금지, 식 · 알고리즘 · 비용 비율만)
> - **무엇 (MLS-MPM)**: 약형의 시험 함수 · 속도를 B-spline 대신 MLS 형상함수로 — 선형 기저 + 2차 B-spline 가중이면 f_i = −Σ_p N_i V_p⁰ M_p⁻¹ (∂Ψ/∂F) F_pᵀ (x_i − x_p), M_p = Δx²/4 · F_p ← (I + Δt C_p) F_p (식 16–18) → ∇N 이 필요 없고 전달 연산이 ≈ 2 배 (Table 2 최적화 MPM → MLS-MPM: P2G 2.09× · G2P 1.94×, 카드 산술).
> - **우리 MPM 의 자리 (우리 코드 판독 · 논문 밖)**: `scripts/mpm3d_compaction.py` `substep()` 2943–3033 행이 논문 §4 의 여섯 단계 그대로다 (`4 * inv_dx * inv_dx` = M_p⁻¹ · `F = (I + dt C) F`).  ⚠ 인쇄된 융합 행렬 Q_p 는 응력 항이 `+` 인데 식 (18) · (26) 과 맞추면 `−` (우리 코드도 `−`) — 원고에는 식 (18) · (26) 을 옮긴다.
> - **검증 수준 = 우리가 기댈 수 없다**: 논문이 보인 것은 *"visually comparable"* 과 Fig. 17 의 에너지 곡선 두 개뿐 (끝값 MLS-MPM ↔ 전통 MPM 0.329 ↔ 0.311 · 0.508 ↔ 0.517, 판독 · 두 방법 모두 젤 시험에서 에너지 ≈ 85 % 소산, 카드 산술).  해석해 · 수렴 차수 · 반력 정확도 0 건 → 판 반력 (wallP) · 기공률의 수치 신뢰는 우리 단위 시험이 져야 한다.  그리고 두 힘 식은 점별로 같지 않다 (∇N ↔ M_p⁻¹ N (x_i − x_p): 노드 옆 1.5 배 · 선형장 재현과 합 0 만 공유, 카드 산술) — 1차 B-spline 접촉 문헌의 해상도 수치를 그대로 옮기지 않는다.
> - **CPIC**: 강체 표면에서 뿌린 색칠 거리장 (노드당 64 비트 — 거리 + 강체당 2 비트) 으로 입자–노드 **호환** 을 정해, 호환 노드와만 전달하고 비호환 몫은 경계 투영 (sticky / slip / separate + 동마찰 μ, 식 25) 을 거쳐 **강체 임펄스**로 보낸다 · 비호환 노드는 입자 자신의 유령 속도 (식 27–28).  separate 두 줄 = [Bardenhagen00] 식 (23) 과 같은 보정이고 기준 속도만 질량중심장 → 강체 속도 (카드 산술).  분리 판정은 **속도뿐** ([Bardenhagen01] 의 견인력 판정 없음).
> - **우리 경계를 그 유형으로 읽으면 (우리 코드 판독 · 2980–3003 행)**: AM 마스크 = sticky (노드 조건) · 판 = slip 꼴 (법선 양방향 고정 — **분리 규칙 없음**) · 바닥 / 옆벽 = separate, μ 0.  판 반력 `wallf` 와 얼린 AM 의 `amf_dn/up` 은 이 논문 임펄스의 격자 노드판인데 재기만 하고 버린다 ⇒ 재설계 후보 **A′-0** = 식 (25) 를 판 · 벽 · AM 에, 후보 **A** = 그 임펄스를 AM 강체 운동에 돌려주는 것 (카드 추론).
> - **저자가 스스로 그은 선 (§8)**: CPIC 는 *"only resolves features at a scale of grid Δx"* · *"sharp corners and narrow gaps"* 불가 · 호환은 이진 · 격자 정렬 · 강체–MPM 강결합 미정식 · 강체–강체는 외부 해법.  복합 양극 압밀의 AM–SE–AM 다리가 곧 좁은 틈 (2차 B-spline 핵 3 셀 ≈ 0.42 µm @ dx 0.141 µm, 카드 산술) 이고, 강체당 2 비트 저장은 16 개까지 (카드 산술) ↔ real_14 AM 457 개.
> - **없는 절반**: 변형체끼리 (SE–SE) 의 미끄럼 · 분리는 다루지 않는다 (단일 속도장 그대로 — §2.3 *"Due to the adoption of a single velocity field, it remains challenging to separate continuum materials in MPM"*).  후보 A′ 의 근거는 여전히 [Bardenhagen00/01] · [Nezamabadi22].  참고문헌 86 건에 Bardenhagen 없음 (카드 확인).
> - **영역 차이**: 소성 예제의 E/σ_y = 5 × 10³ – 8 × 10⁴ (거의 강소성 · 카드 산술 · 단위 미인쇄) ↔ 우리 ≈ 5.1 — 위 [Nezamabadi22] 줄의 11-09 정정 메모 (fixed-corotated 응력 + Hencky 반환) 가 문제 되는 영역을 이 논문은 보증하지 않는다.  Δt 규칙 · CFL 도 인쇄 없음 (일관 단위 가정의 Courant 수 0.018–1.72, 카드 산술) — 우리 판 속도 · 시간 간격 규칙의 출처로 쓰지 않는다.

> 2026-11-10 추가 — `cardenasbarrantes2022_soft_spheres_3d_compaction_nscd` — 층③ (입자 형상 변화) 을 **3D** 에서 입자별 FE + 비정칙 접촉 (NSCD · LMGC90 · nonlinear Gauss–Seidel · 접촉 매개변수 μ 하나) 으로 푼 실례: 구 → 다면체 · 입자 경계는 끝까지 유지 · 구형도 감소 −(ρ̂ − ρ̂0) ≈ 0.6 (φ − φ0)^2.5 (φ − φ0 0.4 에서 0.06–0.07 · 판독) · 입자 안 von Mises 응력 분포가 지수 꼬리 → Gauss 꼴 (표준편차/평균 ≈ 2.9 → 0.5 · 판독) = "입상체 → 연속체 같은 계".  ⛔ **탄성** (색 눈금 σ_vm/E 0.005–0.4 — 분말 재료는 그 훨씬 전에 항복한다) · **구 50 · 100 개** (같은 그룹 2D 판 1500 개의 1/15) · 계산 시간 · 코어 미기재 (저자 p. 319: *"many efforts still need to be made toward numerical optimization and parallelization of algorithms to increase performance and system size"*).  ⇒ **후보 B 의 3D 규모 한계** — real_14 의 SE 32,832 개와 ≈ 330 배 차 (카드 산술); litdb 의 3D MPFEM 선례 (`demirtas2021_mpfem_hollow_sphere_die_compaction` 2000 입자 미만 · < 60 h · `pycompact2025_dem_mpfem_workflow` 569–1033 입자 · 9–24 h) 와 함께 "B = 작은 기준 문제용 · 전극 규모는 MPM" 판단의 근거 +1.  메시 검사 (구 하나를 두 판 사이에서 눌러 Hertz 와 대조): 채택한 808 사면체 (≈ 5.7 변/지름, 카드 산술) 는 δ/d 0.01 · 0.02 에서 Hertz 의 +79 · +31 % · δ/d 0.04 에서 444 +27 % → 808 +4 % → 6685 +11 % → 14 688 −2 % 로 **단조 수렴이 아니다** · 시험 범위 δ/d ≤ 0.06 뿐 (판독) — 우리 단위 시험 U1 (입자 하나 압축 · 지름당 셀 수) 을 등록할 때의 반면교사.

> 2026-11-10 추가 — `cantor2020_compaction_model_highly_deformable_particles` — 층③ (입자 형상 변화) 의 **2D 원전 실례**: 비압축 neo-Hookean 원판 1500 개 × 삼각형 92 개 (NSCD · LMGC90 · 접촉 매개변수 μ 하나) · 원 → 다각형 · 입자 경계는 끝까지 유지 (그림 1).  **단일 입자 상자 시험** (네 강체 벽 사이의 원판 하나 · 메시 92–968 요소 · 다입자 계와 같은 변형 증분) 이 메시 검사이자 압밀 식의 "국소 법칙" 이다 — 우리 단위 시험 U1 과 같은 꼴.  판독: 메시 사이의 φp 차 0.009–0.023 (Pp/E 0.05–0.5) · 가장 고운 968 이 가장 무른 쪽 · 다입자 계산에 쓴 92 요소는 치밀화량이 7–28 % 적다 (카드 산술) · 같은 92 요소라도 하중 방식 (E 를 바꿈 ↔ Pp 를 바꿈) 에 따라 Pp/E 0.32 에서 0.023 차 — 본문 표현은 *"has no major effect"*.  ⇒ U1 을 등록할 때 통과 기준을 수치 (치밀화량 차의 % · 단조 수렴) 로 적는다.  ⛔ **2D · 초탄성** · 계산 시간 · 코어 미기재 · 저자 p. 5: 재료 모델 (plastic 등) 이 바뀌면 *"distinct functional forms, other than logarithmic"* 이 될 수 있다 — 소성 SE 에 로그 꼴을 그대로 맞추지 않는다.

> 2026-11-10 추가 — `cardenasbarrantes2021_soft_pentagons_compaction_micromechanics_nscd` — 층③ (입자 형상 변화) 에 **입자 모양과 재배열**을 더한 2D 실례: 정오각형 / 원판 500 개 × 삼각형 92 개 (NSCD · LMGC90 · 접촉 매개변수 μ 하나 · 면접촉 · 입자 경계는 끝까지 유지).  ① **원형도** R̂ = ⟨4πV/a²⟩: 오각형은 먼저 모서리가 눌려 둥글어지고 (R̂/R̂0 최대 1.011–1.019 · φ ≈ 0.92 · 마찰이 클수록 높다) 그 뒤 불규칙 다각형이 된다 (끝 0.96–0.99 · φ 0.997–0.998 까지 간 μ 0 · 0.1 이 0.970 · 0.962) · 원판은 1 에서 단조 감소 (0.945–0.949 · φ 0.96–0.97) (판독) — MPM 은 입자 번호 승계 뒤 입자별 구형도로 같은 관측량을 낼 수 있다 (조건 R6).  ② **재배열 지표** θ̂ (입자 속도 방향이 균질 변형의 방향에서 벗어난 각 ÷ π): 대표값 오각형 0.340 → 0.047 · 원판 0.165 → 0.033 (μ 0 → 0.8 · 판독) — 각진 입자가 1.4–2.1 배, 마찰 0 → 0.1 한 걸음에 1/3 · 1/2.  원문 p. 4: 재배열은 재밍 뒤에도 계속되고 *"highlights the irreversible nature of the compaction beyond the jamming"* — **탄성 입자여도 압밀은 비가역** (탈압 계산은 없다 · 되돌아오지 않는 양의 값 없음).  ⇒ 우리 단일 속도장 MPM (SE–SE 미끄럼 없음) 은 이 재배열 몫을 못 내고, 구 DEM 은 재배열은 내지만 형상을 못 바꾼다 — frame[5] 분업의 2D 근거 +1.  ③ **조밀해질수록 · 마찰이 클수록 계가 고르다**: 힘 망 균질도 Γ 0.55–0.58 → 0.84–0.90 · 입자 응력의 상대 표준편차 0.44–1.02 → 0.07–0.14 (판독) — 3D 판의 von Mises 분포 좁아짐과 같은 방향.  ⛔ **2D · 초탄성** · 메시 수렴 시험 없음 (PRL 판의 단일 입자 시험이 이 판에는 없다) · θ̂ 는 방향만 잰다 (이동 거리 아님) · 계산 시간 · 코어 미기재.

> 2026-11-10 추가 — `vu2019_soft_grain_compression_beyond_jamming_dic` — 층③ (입자 형상 변화) 의 **실험 쪽 소성 실례**: 같은 장치 · 같은 절차로 초탄성 실리콘 (ν 0.495) 과 탄소성 한천 (σy 500 Pa · ν 0.15) 원기둥을 따로 누르고 대변형 DIC 로 입자 안 F · C (오른쪽 Cauchy–Green) · 불변량 · 고유값 · 𝒞 = √(C : C) 의 분포를 잰다 (응력 · 에너지 장은 재료 가정을 피하려고 일부러 내지 않음 · p. 4).  ① 소성 입자는 모서리 날카로운 다각형 (그림 1f) · 평균 모양은 **압축 축을 따라서만** 납작 · 입자 안은 **전단 띠 없이 고르게** 흐른다 (그림 10c–d · *"plastic materials do not resist well shear strain and tend to plastically deform homogeneously in the whole particle"*) ↔ 초탄성은 가장자리 몇 mm 안쪽에 전단 지배 띠 (𝒞 > 1) · 평균 모양은 거의 원 — 재료 거동이 입자 안 변형 분포의 **꼴**을 바꾼다 (MPM J2 SE 를 SEM 형상과 견줄 때 '어느 꼴이 나와야 하는가' 의 2D 실험 기준).  ② **두 번째 교차** — 초탄성 φh0 ≈ 0.795 (m_𝒞 최소 · 비압축 재료의 팽창이 압축을 앞지름) · 소성 φ0p ≈ 0.99 (m_λ1 최대 · σ_𝒞 · σ_I2 꺾임 · 등방 압축이 전단을 이김) — 자리가 재료에 따라 다르다 (p. 13).  ③ 작은 입자가 큰 입자보다 더 변형 (그림 10 · 우리 SE = AM 틈의 작은 입자 쪽 · 방향만).  ⚠ 2D · 모델 재료 · 하중을 건 채 (잔류 형상 미측정) · 한천은 압축성 — 꼴 · 순서만.

> 2026-11-10 추가 — `bares2021_soft_rigid_mix_experiment_dic_proceedings` — 층③ (입자 형상 변화) 의 **무른 + 단단한 혼합 실험의 앞 판** (위 vu2019 와 같은 장치 · 2022 혼합 실험의 학회판): φ 0.89 의 입자별 첫째 불변량 장 (무른 tr C 1.83–2.11 · 단단한 tr ε −0.016 … +0.011) · 무른 입자 평균 비구형도 1.007 → 1.055 (φ ≈ 0.88 뒤 급증) · 𝒞 확률밀도의 오른쪽 지수 꼬리 [판독].  ① 2D 에서 tr C ≥ 2J (J = 넓이 비) → 무른 입자 안쪽 tr C ≈ 1.90–1.95 = 바닥면 넓이 국부 ≥ 2.5–5 % 감소 (위가 자유 · 카드 산술) — 2D 실험의 φ 를 2D 평면 변형률 계산과 나란히 놓기 전의 한정 (형제 카드들과 같은 부류) ② 단단한 입자의 변형 · 하중은 이 측정의 바깥 (*"deformation is almost exclusively carried by soft particles"* · p. 3) — 우리 MPM 의 얼린 AM (응력 0) 과 같은 빈자리를 실험도 갖는다 ③ 같은 글의 평균 (그림 2 · 0.966) ↔ 분포의 1 차 모멘트 (그림 4 · ≈ 1.03) 가 반대 방향 = MPM 변형장과 견줄 때 통계 단위 (화소 · 입자 · 텐서 평균 뒤 척도) 를 먼저 맞춘다.  ⛔ 초탄성 (가역) · 2D · kPa — 값 전이 없음.

> 2026-11-12 추가 — `clemmer2024_bpm_elastic_grain_compaction_beyond_jamming` — 층③ (입자 형상 변화) 을 **3D 결합입자 (BPM)** 로 — 입자당 점 ~5000 · 입자 1024 개 · **탄성만**.  DEM 이 못 내는 양 = 입자 부피 변형률 ⟨ε_V⟩ ∝ (φ − φ_c)^{3/2} (ν 0.4 는 ν ≈ 0 의 ~1/4) · 비구형도 α − α₀ ∝ (φ − φ_c)^{~5/2} (ν 에 따라 2.3–2.7 · Cárdenas-Barrantes NSCD 와 같은 지수) · 입자별 분포는 정규 · 침대 ν_P 1/2 → ~1/4 (φ − φ_c ≈ 0.1) → 상승 [인쇄 p.11–13 · 판독 최소 0.26–0.30].  [카드 산술] 실제 강성의 LPSCl 을 탄성만으로 300 MPa (φ − φ_c ≈ 0.15) 까지 누르면 ε_V ≈ 1.6–2.4 % · α − α₀ ≈ 0.4–0.6 % — SEM 의 납작한 SE 는 소성이라는 frame [1] / [2] 읽기와 맞는다 (등방 · 단분산 한정).  해상도 · 비용: 입자 반지름 7.5d (점 ≈ 2 160) 에서 압밀 곡선 수렴 · 덩어리 물성 L⁻² · 산포 L⁻³ᐟ² · 비affine L⁻¹ · 다체 항 ×2 · 회전 결합 ×10 · 점 5×10⁶ × 2×10⁷ 걸음 ≈ 40 h × 288 / 480 프로세서.  ⛔ 소성 · 파괴 · 응집 없음 — 결합 수준 소성은 `tovar2026_cold_spray_cathode_composite_dem_plastic_elastic_bond` (결합구 · 단일 충돌) 쪽.

> ⭐⭐⭐ **2026-11-10 추가 — [Homel17] (Int. J. Numer. Meth. Engng 109(7), 1013–1044, 2017): MPM 에서 속도장을 알갱이 수만큼 늘리지 않는 접촉 — 손상장 / 표면 표지장의 기울기로 노드마다 물질을 두 속도장으로 (DFG 분할) → 마찰 접촉 · 분리 · 파괴 뒤 접촉 · 자기 접촉.**
> (`papers/homel2017_mpm_field_gradient_partitioning_fracture_self_contact.md` §0 · §3 · §4 · §8 · §9 · §10; ⚠ 원문 = 출판사 웹 전문 페이지 캡처 (참고문헌 목록 · 각주 없음) · 초탄성 + 스칼라 인장 손상 (**소성 없음**) · 동적 하중 · 정량 검증 전부 **2D 평면변형** · 압밀 · 탈압 · DEM 언급 없음 — 값 전이 금지, 알고리즘 · 검증 설계 · 저자 경고만)
> - **무엇**: 입자 손상 D_p 를 3차 핵 (반경 = 셀 대각선) 으로 합쳐 정규화한 D̄ = D/S 의 기울기를 입자에서 구하고, 노드에는 "얹히는 입자 중 기울기가 가장 큰 것" 을 대표로 (Algorithm 1), 내적 ∇D̄_p · ∇D̄_i 의 부호 (≥ 0 / < 0) 로 입자를 노드마다 장 0 / 1 에 보낸다 (Algorithm 2).  두 장이 있는 노드에서 분리 조건 (완전 손상 입자 ≥ 1 ∧ 장별 평균 손상의 작은 쪽 > D̄^min = 0.25) 이 서면 [Bardenhagen00/01] 과 같은 마찰 접촉 (질량중심 속도 · 보정 법선 · Coulomb μ · 다가올 때만), 안 서면 두 장을 질량중심 속도에 묶는다 (Algorithm 3).  손상 자리에 max(s_p, D_p) (s_p = 표면 표지) 를 넣으면 한 재료 묶음의 표면끼리도 접촉 = **자기 접촉** — 장 수가 알갱이 수와 무관.
> - **왜 물체별 장이 막히는가 (원문 §1.1.1)**: *"The four-color theorem states that any 2-D domain can be partitioned to avoid edge-to-edge contact of matching fields with no more than four fields 45.  In 3-D, there is no analogous theorem limiting the number of required fields"* · 장 N 개면 접촉 쌍 N(N − 1) · *"they do not strictly prevent interpentrability for N > 2 fields"*.  ⇒ 위 [Bardenhagen00] 줄의 3D 규모 산술 (알갱이별 장 ≈ 30 TB) 의 출구 후보: 장 2 개 = 1.81 GB (384³ · f32 · 카드 산술) — 대신 입자마다 반경 √3 Δx 의 이웃 ≈ 174 개 (2D 는 25 개 · 카드 산술) 를 훑는다.
> - **우리 MPM (한 속도장) 의 결함에 붙은 크기 (2D · 다른 재료 — 방향만)**: *"A single velocity-field MPM solution can produce artificial 'welding' of material interfaces"* (§1) · *"a tensile member containing a single layer of failed (or even deleted) particles can still support a tensile load"* (§1.1.2 — 탈압 때 계면이 안 열리는 것과 같은 부류, 카드 추론) · Charpy 에너지 수지: 기대 파괴 에너지 354.1 mJ (인쇄) 대비 소산 한 속도장 437 / 407 / 378 ↔ 분할 387 / 373 / 368 mJ (Δx 1 / 0.5 / 0.25 mm · 판독 · 탄성 충돌의 기준 소산 2.5 % 포함) · Brazilian 파쇄의 평균 속도 한 속도장 ≈ 45 → 113 → 132 ↔ 분할 ≈ 107 → 147 → 139 m/s (입자 1.4 만 → 5.7 만 → 13 만 · 판독) — 한 속도장의 오차는 격자를 조여야만 준다.
> - **검증 수준**: 자기 접촉은 판 사이 빌릿 압축 (μ 0.04 · σ_t 200 MPa) 과 쐐기–원판–블록 문제에서 미리 나눈 다중 장 해와 *"nearly identical"* — **눈 대조** (오차 노름 · 판 반력 없음 · 접촉 해석해 시험 없음).  Kalthoff–Winkler 균열 각 59.1° (XFEM 60° · 실험 70°) · 균열 속도 2.0 km/s (한 속도장 1.7).  **한 노드에 셋 이상이 만나는 경우의 정량 시험은 없다** — 분할은 노드마다 접촉 평면 하나를 가정 (§2.2).
> - **비용 (2D · CPU 16 스레드 · 셀당 2 × 2 × 1)**: 입자 3.2 만–15 만에서 한 속도장 대비 +30–50 % · 이웃 정렬 < 0.1 % · 맞춤 기울기 1.23–1.27 ↔ 0.89–1.01 (인쇄).  3D 값 없음 (이웃 수 ≈ 7 배, 카드 산술).
> - **우리에게 걸리는 것**: ① 처음부터 닿아 있는 알갱이는 표면 탐지로 못 찾아 표지를 **칠해 넣어야** 한다 (§2.4) — 우리 `--se-dump` 씨앗은 점마다 SE 구 번호가 있어 가능 (우리 코드 판독 · `se_id_base`) ② 표지 띠 두께 · 핵 반경 · 노드 지지 폭 (논문 삼선형 2 셀 ↔ 우리 2차 B-spline 3 셀) 의 관계는 논문에 한 구절뿐 → 우리 이산화에서 다시 잴 것 (표지를 두른 입자 하나가 스스로 갈라지지 않는가) ③ 분리는 속도 판정뿐 · 점착 없음 · 표지는 지워지지 않음 — [Bardenhagen01] 의 견인력 판정이 없다 ④ 인쇄 어긋남: 식 (11) 의 '바깥 법선' ↔ 접촉 조건 셋의 부호 · Algorithm 3 22 행 · τ = c_f/ℓ · Table 1–3 (G_f 22.3 ↔ 본문 22.13 — 354.1 mJ = 22.13 × 16 mm² 가 본문 값을 지지, 카드 산술) → 식은 단위 시험으로 고정.
> - **R7 (AM 파괴)**: 손상 (Rankine 연화 / 시간-파괴 · 인장 주응력만 깎음) + Weibull 크기 의존 강도 + 분할이 한 벌 — 깨진 뒤 파편의 마찰 접촉까지.  한 속도장 + 손상만으로는 파편 크기 · 속도가 격자에 묶인다 (Fig. 16 ↔ 17).  `devaucorbeil2020_mpm_after_25_years_review` 카드가 *mixed* 접근으로 가리키던 원전.  재료값 (σ_f · G_f · Weibull m) 은 가져오지 않는다.

> 2026-12-24 추가 — `tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact` [Tupek21] (M. Tupek · J. Koester · M. Mosby, arXiv:2108.02259v1 (2021) · DOI 10.48550/arXiv.2108.02259 · 계산과 1D 분석만) — **APIC 격자 전달을 접촉에만 쓰고 물체 내부는 유한요소로 푼 방법: 붙는 틈이 그림에서 사라지고 운동량이 정확히 지켜지며, 전달을 한 번 더 걸어 (N = 1) 떨어짐을 되살린다 — ⚠ 탄성 블록 둘의 충돌과 경사면 미끄럼만 · 소성 · 압밀 · 탈압 · 셋 이상의 물체 없음 · DEM 언급 0.**
> · 원문 [p.2 · p.4–6 · p.9 · p.11 · p.14]: 경계 절점의 속도와 그 기울기 몫 B 를 공용 격자에 보냈다 되받은 값 쪽으로 끄는 가속도를 더한다 · 접촉 짝 탐색도 접촉 강성도 없다 · 떨어짐은 제 표면 바깥으로 당기는 속도 변화 (Δv·n > 0) 만 골라 지우고 수렴은 분석하지 않았다 · 격자 틈은 *"lead to larger total volumes than physically expected"* 이고 격자를 줄이면 없어진다 (위 2026-11-10 `homel2017_…` 줄의 §4.2 틈 경고와 같은 방향).  틈이 0 이 되는 까닭은 *"not yet fully understood"*, 물체가 접촉력을 잃고 서로 파고드는 영역이 남아 있고 경계값은 없다.
> · 판독 [Fig. 2 · 3 · 9 · 11 · 카드 산술]: 마지막 컷에서 두 블록 앞면의 어긋남이 APIC 는 세 메시 모두 한 화소 (0.01 단위) 안 ↔ PIC 는 고운 메시에서 격자 간격의 약 1.6 배 (투영된 거리 · 겹침은 보이지 않음) · 에너지 손실 (요소 변 h 1 → 0.0625 · N = 1) APIC 53 · 64 · 50 · 23 · 13 % ↔ PIC 61 · 52 · 70 · > 71 · 71 % (h 0.5 에서는 APIC 가 더 잃는다 · N = 0 이면 h 1 에서도 · 그림의 에너지는 B 의 운동 에너지를 뺀 값이라 [각주 3] 이 차이가 모두 진짜 손실인지는 모른다) · 30° 경사면 끝 변위 오차 +0.5 · +1.0 · +1.9 % (μ 0.1 · 0.15 · 0.2 · APIC · h 0.25).
> · 우리 MPM 과 견준 줄 [카드 해석]: 전달은 같은 APIC 다 (꼴 함수는 4 절점 · D = ½ 간격² ↔ 우리 3 절점 · ¼ dx²).  그러나 이 논문은 변형을 유한요소에서 얻고, 우리는 같은 격자 기울기로 변형까지 갱신한다 → 틈이 닫히는 움직임이 우리 쪽에서는 표면 물질점의 압축으로 쌓일 수 있다.  그래서 이 논문은 **"APIC 라서 틈 0" 을 우리에게 그대로 옮길 근거가 되지 않는다** (이 논문에 물질점끼리의 시험은 없다 · 아래 두 블록 누름 시험으로 가른다).  틈 1 셀 = SE 지름의 ≈ 14 % (dx 0.141 µm · 지름 ≈ 7 셀) 규모라는 위 `homel2017_…` 틈 경고 줄의 산술은 그대로 두고 따로 잰다.
> · 우리 쪽: 후보 B (입자마다 유한요소) 의 접촉 부품 후보 — 접촉 격자가 입자 수와 무관하게 한 장 (384³ · f32 면 ≈ 0.91 GB ↔ 알갱이별 장 ≈ 30 TB) · U2 (30° · μ 0.1–0.2 · 강체 해석해) 와 U5 (각운동량 z 3.853×10⁶ 유지 · 처음 운동 에너지 1.057×10⁸) 의 주요 조건이 인쇄돼 있다 (경사면 시험에는 재료 모델 이름과 블록을 올려놓은 처음 자리가 없음 · 그 밖에 빠진 것은 카드 §16) · 단계 3 (전달만 PIC ↔ APIC 로 바꾼 견줌의 선례) · U6 앞의 작은 시험 (탄성 블록 둘을 다가오게 해 누르고 평형의 틈 ÷ dx 를 dx 셋으로).
> · ⛔ "APIC 면 MPM 접촉 틈이 0" 으로 인용하지 않는다 · ⛔ "기존 접촉보다 10–100 배 빠르다" 를 옮기지 않는다 (*Anecdotally* · 시간 표 없음) · ⛔ 인쇄된 식 (32) · (41) · (42) · (49) · (62) 를 그대로 코딩하지 않는다 (카드 §13-B) · ⛔ 배경 격자 ÷ 요소 변 2 를 규칙으로 옮기지 않는다 (경사면은 0.5 · 까닭 없음).

> 2026-12-27 추가 — `guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone` [Guilkey23] (J. Guilkey · O. Alsolaiman · R. Lander · L. Bonnell · J. Cook, *Comput. Methods Appl. Mech. Engrg.* 415 (2023) 116260 · DOI 10.1016/j.cma.2023.116260 · MPM (CPDI · 벌칙 접촉) · 2D 탄성 원판 149 개 + 3D 사암 두 시료) — **알갱이 사이 결합을 응집 영역 (CZ = 겉면 사이의 넓이 있는 스프링) 으로 MPM 격자에 거는 방법과 끊김 규칙 — ⚠ 압력을 빼면서 끊어지는 계산은 없다: 내리는 시험은 끊김 변위 20 µm 이고 (저자가 최대 응력에 닿지 않았다고 적었고 (p.18) 식의 최대 응력은 법선 벌어짐 10 µm 에서 나온다 → 끊긴 결합 없음 [카드 해석]) 끊어지는 시험 (0.1 µm) 은 올리기만 했다 · 소성 0 · 배경 격자 수렴 0 · DEM 언급 0.**
> · 원문 [p.3–8 · p.20]: 두 물질의 격자 속도 차를 CZ 자리에서 적분해 벌어짐을 얻고, 힘은 모양 함수 × 노드 질량으로 나눠 외력에 더한다 · 벌어짐이 한계를 넘으면 그 방향의 응력을 0 으로 끊는다 (원래 식은 돌아오면 다시 붙는다) · CZ 는 350 bar 까지 눌렀다 약 5 bar 로 푼 뒤 1 µm 안의 겉면 짝에 **한 번만** 심고 법선을 갱신하지 않는다 · CZ 수를 두 배로 하면 무너지는 압력이 약 10 % 낮아지고 (묶음 하나 · 두 점) 수렴은 저자가 열어 두었다.
> · 판독 · 카드 산술: 표의 최대 응력 3–240 GPa 는 강도가 아니라 스프링 기울기를 정하는 수다 — 법선으로 0.1 µm 벌어져 끊길 때 실제 응력은 그 2.7 % (시험 3–7: 1350 → 84 MPa), 든 일은 68 → 4.2 J/m² 이고 (접선은 인쇄된 식대로면 둘 다 2 배 · 어느 쪽으로 끊겼는지는 원문에 없음), 옆벽 없이 눌러 무너진 피스톤 압력은 800 → 100 bar 다.  한 단 (300 ↔ 350 bar · 하중을 건 채) 에서 준 축 변형 가운데 되돌려도 남는 몫은 결합 없이 (μ 0.05) 55 %, 끊기지 않는 결합이면 22 → 9 % (결합이 뻣뻣할수록 작다) — 탄성 알갱이의 자리바꿈 몫이고 큰 탈압의 되돌아옴이 아니다.
> · 우리 값과 견준 줄 [카드 산술 · 층위가 다른 값을 한 식에 넣은 크기 감각 · 우리 냉간 압축 입계의 값은 하나도 없다]: 곧은 스프링 + 끊김 꼴에 LPSCl **소결** 펠릿의 국부 강도 91.1 ± 14.5 MPa (`ning2023_dendrite_initiation_propagation_li_ssb` · 미세 외팔보 3 개 · 입계 파괴는 간접 증거) 를 넣으면 끊김 변위는 결정 벽개 0.43 J/m² (`xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes` · DFT) 로 9.4 nm = 우리 dx (0.141 µm) 의 1/15, 펠릿 G_c 5.31 J/m² (`song2025_porous_argyrodite_modulus_fracture_toughness` · 실측 K_Ic · E 에서 셈한 평면변형 값 · 저자의 평면응력 값은 6.15) 로 117 nm = 0.83 dx 다 ↔ 이 논문은 0.02 칸으로 돌렸지만 칸을 바꿔 보지 않았다.  우리 SE–SE 한 속도장은 이 논문의 '한 덩이' 처리와 같고, 그 처리는 사암의 전단 모듈러스 G 를 기공이 가장 가까운 실험의 1.3–2.2 배, 체적 모듈러스 K 를 1.07–1.6 배로 잡았다 (Fig. 37 [판독] · 탄성 작은 변형이라 방향만).
> · 우리 쪽: 단계 6 · U3 — 결합을 처음 닿을 때 · 가장 세게 눌렸을 때 · 다 푼 뒤에 심는 세 팔을 견준다 (이 논문은 셋째뿐이고, 심는 때가 응력 0 의 기준을 정한다 [카드 해석]) · U4 — 평평한 블록 떼기에서 최대 힘 ÷ (끊기는 응력 × 넓이) 를 dx 셋으로 · 시간 간격 — 결합 기울기가 2M/dx (M = 종파 탄성률 26 GPa → 우리 ≈370 GPa/µm) 를 넘으면 CFL 보다 줄여야 한다는 어림 [카드 산술 · 원문은 한계가 있을 것이라고만 적고 조사하지 않았다 (p.9) · 겉면 노드는 질량이 작아 더 낮을 수 있음].  [Nairn18] 의 부착은 이력이 없어 다시 붙지만 CZ 는 짝마다 벌어짐을 기억한다.
> · ⛔ '탈압 때 입계 분리를 푼 MPM' 으로 인용하지 않는다 · ⛔ 최대 응력 200 GPa 를 결합 강도로 옮기지 않는다 · ⛔ 사암 일치를 예측으로 쓰지 않는다 (*"some trial and error"* 로 고른 매개변수) · ⛔ 접선 결합의 세기를 표에서 옮기지 않는다 (인쇄된 식은 q (접선 ÷ 법선 분리 일) = 1 이라 접선 최대 응력이 들어가지 않고, 표의 값으로는 q 가 0.43 이 된다 · 카드 §14-2) · ⛔ 뺄 때의 K · G 를 그대로 쓰지 않는다 (총 응력비로 나눈 값 · 증분비면 μ 0.6 에서 −11 / +13 % · 카드 §14-4).

> 2026-12-27 추가 — `nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` [Nairn20] (J. A. Nairn · C. C. Hammerquist · G. D. Smith, *Comput. Methods Appl. Mech. Engrg.* 362 (2020) 112859 · DOI 10.1016/j.cma.2020.112859 · MPM (물질마다 속도장 · GIMP · CPDI) · 2D 탄성) — **접촉 법선과 틈을 격자에 모은 값이 아니라 노드 둘레의 물질점에서 정하는 법 (로지스틱 회귀 = LR): 틈 보정에는 쓸 수 있고 (정답과 맞춘 것은 격자에 나란한 평평한 면 하나), 떨어짐은 규칙만 있다 — ⚠ 하중을 내리거나 떼는 계산 0 · 소성 0 · 기운 면 · 미끄럼의 정답 시험 0 · 부착 0 · DEM 언급 0.**
> · 원문 [p.5–9 · p.11 · p.14 · p.16]: 노드 둘레 물질점 (2D 약 16 · 3D 약 64) 을 두 무리로 가르는 면 → 법선 · 가장 튀어나온 두 점의 겉 사이 거리 (겉 = 변형된 타원체) → 틈 · 닿음 = 다가옴 **그리고** 틈 < 0 (틈만 보면 겹친 채 멀어지는 노드를 붙들어 나빴다고 적음 · 자료 없음) · 접촉을 한 걸음에 두 번 고침 (완전히 붙이면 한 덩이와 같아야 한다) · 셋 이상 만나는 노드는 나머지를 묶는 어림 (운동량이 정확히 보존되지 않음) · 비용은 다른 다물질 방법보다 약 +55 % (한 속도장 대비가 아니다).
> · 판독 · 카드 산술 [Fig. 2B · 틈 1.5 칸을 닫는 두 블록 · 응력 −0.5 MPa 기준 · 격자선 위 / 칸 가운데]: 닿았다고 잡을 때 남은 틈은 속도만 보면 0.93 / 1.43 칸, 위치 차 − 0.8 칸 (위 [Nairn18] 의 틈 식) 이면 0.07 / 0.31, LR 0.00 / 0.01.  타원 30 개를 75 % 누른 응력은 LR 105 ↔ 0.8 칸 식 80 GPa [p.14] — 소성 없는 탄성 · 100 m/s · 기공이 닫힌 뒤 고체를 반으로 누른 상태의 값이고 정답이 없다.
> · 우리 값과 견준 줄 [카드 산술 · 해석]: 우리 한 속도장 (2차 B-spline · dx 0.141 µm) 이 서로를 느끼기 시작하는 틈은 기하로 1.5–2.5 칸 = 0.21–0.35 µm = SE 지름 (≈7 칸) 의 21–35 % 다 ([Nairn18] 카드 §4-F) — 이 논문의 GIMP 판독 0.93 · 1.43 칸은 GIMP 받침으로 한 같은 셈 (1.0 · 1.5) 과 맞아 "노드를 처음 나눠 가질 때 닿는다" 는 규칙을 받친다 (우리 B-spline 값의 확인은 아니다).  모양 함수가 같으면 다가올 때 한 속도장은 속도 조건과 같은 틈에서 시작하고, 다른 점은 멀어질 때 놓지 않는 것이다.  굽은 겉면에서 LR 의 틈이 얼마나 맞는지는 이 논문에 없다 → 알갱이에 쓰기 전에 원판 둘로 먼저 잰다.
> · 우리 쪽: 후보 A′-0 (판 · 벽 · 구 AM 은 겉면을 식으로 아니 회귀 없이 틈의 정의와 두 조건만) · 후보 A′ · 단계 3 (입자별 장 쪽 판정을 하나로 고정) · U0 (두 번 고치기) · 단계 2 (틈 닫기 시험 · 우리 받침이면 처음 틈을 3 칸으로) · **단계 6 · U4 에는 새 시험이 필요하다**: 같은 두 블록을 닫았다가 같은 속도로 열어 응력 0 이 되는 때 ↔ 이론, 남은 당김 응력, 놓이는 틈 (칸) 을 잰다 · U6 (누른 끝에 접촉 노드의 대략 10–25 % 가 셋 이상을 본다 [2D · 판독 · 타원 약 18 × 12 칸 · 받침과 세는 법에 따라 갈림]).
> · ⛔ '탈압 때 분리를 검증한 MPM 접촉' 으로 인용하지 않는다 · ⛔ "접촉 오차가 압밀 응력을 20 % 낮춘다" 로 옮기지 않는다 (위 조건 · 0.8 칸 식은 20 % 단축 시험에서는 거꾸로 14 % 까지 뻣뻣했다 · 두 계산은 모양 함수도 다름) · ⛔ 인쇄된 식 10 (분자 부호) · 식 51 (부등호) 을 그대로 코딩하지 않는다 (카드 §14-5) · ⛔ 두 블록의 속도를 "파속의 0.05 %" 로 옮기지 않는다 (Fig. 2B 에서 되짚으면 0.354 m/s · 밀도가 원문에 없음 · 카드 §14-4).

> ⭐⭐ **2026-11-11 추가 — [Gritton17] (Modelling Simul. Mater. Sci. Eng. 25, 045005, 2017): MPM 에 확산을 얹은 화학–역학 양방향 결합 — 명시적 MPM 의 준정적 장치 (밀도 인위 증가) 의 제3자 선례 + 접촉 없는 한 속도장으로 '넣었다 빼기' 를 끝까지 돌린 그림.**
> (`papers/gritton2017_mpm_chemomechanical_coupling_silicon_anode.md` §0 · §3 · §4 · §8 · §9 · §10; ⚠ **규소 음극 나노기둥** (a-Si · K 67 · G 31 · σ_Y 1.4 GPa · 물성 출처 미인쇄) · 기둥 하나 + 기판 — **가압 · 압밀 · 기공 · 다입자 · 접촉 · DEM 언급 없음** · 정량 검증 = 1D 확산 해석해 하나 · 3D 격자 · 입자 수 · 쓴 밀도 미인쇄 — 값 전이 금지, 방법 · 시험 꼴 · 저자 고백만)
> - **무엇**: CPDI-MPM (Uintah) 의 물질점에 정규화 리튬 농도를 싣고, 확산을 운동량 풀이와 같은 다섯 연산 (질량 · 농도 P2G → 격자 농도 기울기로 입자 유속 → 유속 발산 → 입자 갱신 · 식 4–8) 으로 푼다.  응력 → 확산은 경험식 D = D₀ e^(αc − βp) 하나 (압축만 늦춤 · p_max 에서 잘림 · 식 23 — 압력 기울기가 리튬을 미는 항은 구현 안 함), 농도 → 응력은 변형률 속도의 **덧셈 분해** d = d^e + d^p + d^c, d̄^c = η ċ I (η 0.56) 를 넣은 hypoelastic–plastic (회전 전 자리 · J2 완전 소성 / 선형 등방 경화 · 식 25–39).
> - **준정적 장치 = 밀도 인위 증가** (식 40–49): 탄성파 시간 간격 (≈ 10⁻¹² s) 이 확산 쪽 (0.05 s) 보다 10 자리쯤 작아 밀도를 올린다 — 근거 = 확산의 시간 척도에서 ∇·σ = 0 · a = (2G/ρ)∇·ε_dev + (3K/ρ)∇·ε_vol (밀도는 가속도에만 들어간다).  시험 = 밀도가 10⁵ 배 · 10⁶ 배 다른 두 쌍 (2.33e3 ↔ 2.33e8 · 2.33e18 ↔ 2.33e24 kg/m³ — 본문은 둘 다 *five orders*) 을 같은 시각에 반쪽씩 나란히 (Fig. 3 · 4) — 저자 판정은 눈 대조 (*"qualitatively … small"*).  카드 판독: 윤곽 높이 차 ≤ 1 % · 겉면 속도 ÷ 종파속 ≈ 5e-5 ↔ 1.6e-2 · 6e-6 ↔ 6e-3 — **우리 판 Mach 0.01–0.03 과 같은 자릿수의 스케일링에서 형상은 거의 같았다는 제3자 사례, 단 응력 · 반력 비교는 없다.**  우리 실측 (같은 스트로크면 기하는 같고 정착 응력 ÷ 목표만 +9.0 % · 다른 침대 σ +4.8 %) 과 같은 방향 → **재하율의 흔적은 형상보다 응력에 먼저 난다** (준정적 사다리의 판정량에 판 반력 · 정착 응력).
> - **한 속도장 = 붙은 계면** (§4.6 · Fig. 9 · 10): 기둥은 기판에 *affixed* — 본문에 'contact' 0 회.  저자: 실험의 바닥 반경 팽창 ∼20 % 가 *"sliding between the anode and the substrate material or deformation in the substrate"* 가운데 어느 쪽인지 **unknown** — 계산은 기판 변형만 시험할 수 있다.  변형 기판은 기둥에 끌려 올라와 턱이 되고 밑이 파인다 (카드 판독).  = 우리 MPM 의 SE–AM · SE–판 붙음과 같은 상태 (`grid_v` 한 벌 · 우리 코드 판독) → 후보 **A′-0** (판 · 벽 · AM 자리의 미끄럼 · 분리 규칙) 은 "물을 수 있는 질문" 을 넓히는 일이다.
> - **'넣었다 뺀 뒤'** (탈리튬화 = 자유 변형률 제거 · Fig. 10 · 9 코어 · 27,472 걸음 · 48.57 h): 카드 판독 — 완전 리튬화 폭 ×1.45 · 가운데 높이 ×3.4 · 회전체 부피 ≈ ×5.0 → 끝 폭 ×0.98 · 높이 ×1.35 · 부피 ≈ ×1.1 = 부피는 돌아오고 모양은 안 돌아온다 (소성) · 계면은 끝까지 붙어 있고 기판에 자국.  되돌아오는 탄성량 · 응력 · 계면 열림의 값은 없다 → 단계 6 의 '한 속도장 팔' 기준선 그림으로만.
> - **검증 수준 = 기댈 수 없다**: 1D 순수 확산 ↔ 해석해 (O(h) 로 보고 · 인쇄된 노름 √(Σe²)/N 을 그대로 읽으면 RMS 로는 기울기 ≈ 0.4 · 카드 산술) 뿐.  결합 · 역학 · 3D 수렴 · 실험 정량 대조 0 건 (초록의 *"validation tests with experimental results"* = 전선 뒤 농도 0.5–0.6 / > 0.7 ↔ 실험 ∼0.67 의 말 대조).  손잡이 다섯 (α · β · p_max · 유속 · η) 에 맞춘 대상 없음 (*"the deformation behavior can vary based on what tuning parameters are chosen"*).
> - **자유 변형률의 함정 (카드 판독 · 논문 밖)**: η 0.56 은 1.56³ = 3.80 (+280 %) 으로 고른 값인데 속도 꼴 (식 33) 을 적분하면 exp(3η) = 5.37 — 그림 판독은 ×4.0–5.0.  AM 충방전 부피 변화를 MPM 에 넣는다면 (흐름 밖 · 지금은 접촉 원장 후처리) 계수는 로그 변형률 기준 + "구속 없는 균일 팽창의 부피비" 단위 시험부터.
> - **이산화 · 영역 차이**: CPDI (입자 영역 추적 — 높이 ×3.4 까지 늘어남) ↔ 우리 MLS-MPM (2차 B-spline · 영역 추적 없음 → 늘어나는 구역의 물질점 간격 ÷ dx 를 감시량으로 · 카드 추론) · 덧셈 (속도) 꼴 hypoelastic ↔ 우리 로그 변형률 J2 반환 (SVD) · E/σ_Y ≈ 58 ↔ 우리 ≈ 5.1 (연화값) · 실제 계수 그대로 (물체 하나라 재배열이 없다 — 연화 틀과 중립).  인쇄 어긋남: 식 (13) 지수에 t 없음 · 식 (15) ÷ N · 식 (18) 번호 칸 · 식 (46) 6.8e-11 s (산술 1.47e-12 s) · Fig. 3 · 4 캡션.

> ⭐⭐ **2026-11-11 추가 — [Bardenhagen05] (J. Mech. Phys. Solids 53, 597–617, 2005): 입자 기법 (GIMP) 으로 기공 90 % 인 구조를 '완전 치밀화' (공칭 변형률 90 %) 까지 누른 계산 — 한 속도장의 붙는 접촉으로 조밀 끝까지 간 선례 + 남는 기공 ≈ 35 %.**
> (`papers/bardenhagen2005_mpm_foam_densification_simulation.md` §0 · §3 · §4 · §8 · §9 · §10; ⚠ **발포체 단위 셀** (탄성 neo-Hookean 뼈대 · K 10.2 · G 7.2 GPa · 상대밀도 7.9 · 9.6 % · 사실상 기공 하나) — **분말 · 입자 층 · 소성 · 마찰 · 탈압 · 격자 수렴 시험 · DEM 언급 없음** · 정량 검증 = 꽉 찬 블록 해석해 1 건 · 단위 셀 크기 · 셀당 물질점 수 · 시간 간격 · 계산 시간 미인쇄 — 값 전이 금지, 방법 · 시험 꼴 · 저자 문장만)
> - **무엇**: 명시적 GIMP (contiguous-particle · 격자는 매 걸음 처음 배치로) · 접촉은 *no-slip* (알고리즘 미기재 — 한 물체의 자기 접촉이라 격자 한 벌의 속도장이 주는 붙음으로 읽힘 · 카드 판독) · 위 일정 속도 피스톤 · 아래 대칭면 · 옆 주기 (일축 변형).  규칙 격자를 흔든 lattice 는 snap-through 로 평평한 고원 (≈ 10 MPa), 손으로 만든 random 은 단조 증가 — Gibson–Ashby 고원 진입 응력 (5.5 · 8.1 MPa · 카드 판독) 의 1.5–3.9 배.
> - **FEM 이 이 문제에서 어려운 까닭 (원문 p.599)**: 형상 이산화 · *"Large strains result in numerical inaccuracies as Lagrangian meshes become too distorted or Eulerian meshes require extensive material advection"* · *"Common algorithms, such as master and slave, require the identification a priori of candidate contact surfaces, which is only possible early in the deformation for foam microstructures, if at all"* → *"foam micromechanics simulations with FEM have been forced to focus on modest deformation foam behavior"* — 후보 B 와 견줄 때의 인용처 (2005 년 시점 · 발포체).
> - **준정적 = 판 속도 ÷ 종파속 0.03** (90 % 압축에 파 통과 30 번 · 인공 점성) + 절반 속도 런 1 건 — 저자 판정 *similar* (눈).  카드 판독: 평균 반력의 비 (빠름 ÷ 느림) 가 탄성 구간 1.02 · 무너지는 구간 (ε 0.3–0.55) **1.35** · 치밀화 초입 1.09 · 구조의 겉보기 파속 기준으로는 판 속도가 0.05–0.12.  = 우리 `--platen-mach` 0.01–0.03 과 같은 자릿수의 제3자 사례이자, 고체 파속 기준 Mach 만으로는 구조가 무너지는 (접촉망이 막 생기는) 구간의 준정적을 보증하지 못한다는 사례.  방향은 우리와 반대 (그 논문: 빠를수록 반력↑ · 우리 MPM: 판 Mach 0.03 → 0.01 에서 느릴수록 응력↑ — 같은 변형에서 +4.8 % · 정착 응력 +9.0 %) — 재하율 효과의 부호는 무엇을 어디서 재는지에 달려 있다 (카드 추론).
> - **검증 수준**: 꽉 찬 블록 (1 mm³ · 셀 0.01 mm) 일축 변형 ↔ 해석해 — 끝 (ε 0.9) ≈ 5 % (그 자리의 5 % 는 판 위치 0.32 셀 · 카드 산술) · 구간 평균은 어디서나 +5.5–6.6 % 한쪽으로 (카드 판독).  발포체 계산에는 격자 수렴 · 에너지 점검 없음.  → "MPM 이 큰 변형 압축에 검증됐다" 의 근거로는 이 한 건까지만.
> - **남는 기공 ≈ 35 % 의 정체 (카드 산술)**: ε 0.9 에서 기공 0.345 · 0.384, 고체의 평균 부피비 J 0.84 · 0.63, 반력 3.9 · 6.7 GPa (K 의 0.38 · 0.65 배) — random 은 반력 ÷ 고체 분율 (10.8 GPa) 이 J 0.63 인 일축 변형 응력 (11.0 GPa) 과 맞는다 = '틈을 낀 채 통째로 눌린 탄성 뼈대'.  탄성 + 붙는 접촉에는 틈을 메울 기전 (소성 유동 · 미끄럼) 이 없다 ↔ 우리 MPM (붙음 + J2 소성 · 얼린 AM 이 하중을 지지 않는 설정) 은 반대쪽 끝 (ε_sphere 1.13 % · `fam_platen_prereg_20260812.md` §11).  ⇒ 35 % 를 SE 에 옮기지 않는다 — 옮길 것은 "접촉 규칙과 재료 법칙이 남는 기공을 정한다" 는 틀.
> - **붙는 접촉의 잔류 기공은 해상도에 달릴 수 있다 (카드 추론)**: 한 속도장의 접촉은 표면이 닿기 전 (셀 크기 급 거리) 에 걸린다 ([Bardenhagen01] §2.1).  strut 지름 10–14 셀 · 틈 0.5–1 셀이면 틈이 뼈대 부피의 7–21 % = ε 0.9 에서 기공 5–20 %p 급 (가정: 단위 셀 1 mm) — 그 논문은 재지 않았다 → 우리 U6 의 관측량에 기공을 넣는다.
> - **매끈한 선의 함정 (카드 판독)**: 5차 다항 맞춤선은 느린 런 쪽 (rms 2 ↔ 13 MPa) 인데 Fig. 6 · 10 에서 빠른 런의 원자료 · 다른 셀의 선과 한 그림에 놓인다 → '재료 상수 두 배 = 반력 두 배' 의 중간 변형률 근거는 속도가 섞인 비교 (원자료 평균으로는 ×1.8 · 치밀화 구간은 ×2.00–2.11).  두 배 자체는 탄성 · 속도 무관 재료의 차원 논리다.

> ⭐⭐ **2026-11-12 추가 — [Sadeghirad11] (Int. J. Numer. Meth. Engng 86, 1435–1456, 2011): MPM 이 큰 인장에서 수치적으로 끊기는 문제 (extension instability) 의 원전 정의 + 입자 영역을 전체 변형 경사로 실어 나르는 CPDI — [Gritton17] · [Homel17] 이 쓴 변종의 원전 · "우리 B-spline MLS-MPM 은 어디까지 늘어나도 되는가" 의 시험 꼴 (숫자 문턱은 없음).**
> (`papers/sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability.md` §0 · §3 · §4 · §8 · §9 · §10; ⚠ **2D 평면 변형률 · 검증용 가상 재료** (압축성 neo-Hookean · E 1e6–1e7 Pa · ν 0 · 0.3) · 동적 (MMS 체적력 · 계단 중력) — **소성 · 접촉 알고리즘 · 압밀 · 탈압 · 3D 시험 · 계산 시간 · B-spline · DEM 언급 없음** · 원문 격자 기저 = 선형 hat — 값 전이 금지, 정의 · 식 · 시험 꼴 · 방법끼리의 상대 수치만)
> - **세 불안정의 원전 문장**: 셀 넘김 = *"due to the lack of smoothness of the grid basis functions"* (p.1436) · ringing = *"a sudden jump in basis function gradient as a particle crosses a cell boundary"* (표준 MPM · p.1440) · **extension instability** = *"when the particles become separated to the extent that their regions of influence no longer overlap"* (영역 고정 GIMP · p.1440).  원문 낱말은 *extension instability* — *numerical fracture* 0 회 · SPH 의 *tensile instability* 와 다르다고 저자가 적었다 (p.1454).
> - **CPDI**: 영역 벡터 r₁ⁿ⁺¹ = Fₚⁿ⁺¹ r₁⁰ (식 21 · F 는 영역 안에서 일정 가정) + 대체 기저 = 표준 격자 기저를 영역 네 모서리에서 Q4 보간 (식 22) → φ_ip = 모서리 넷 평균 · ∇φ_ip = 모서리 값 + r 의 닫힌 꼴 (식 25 · 26).  1D 노드 내부력 정확 · 단위 분할 · 멀리 떨어진 입자도 *"remain 'in contact'"* (p.1446).  비용 = *"comparable with original GIMP"* (말뿐 · 시간 수치 0).  ⚠ 식 (26) 은 r 을 변 전체 벡터로 · 모서리를 반시계로 읽을 때만 선형장을 재현한다 (Fig. 2 의 반 길이 화살표로 읽으면 ½ · 카드 산술) → 구현 전에 단위 시험으로 규약 고정.
> - **방법끼리의 수치 (2D · 벡터 판독)**: 축 정렬 MMS (±31 %) 가장 고운 격자의 그림 오차 표준 MPM 9.9e-6 · uGIMP 2.0e-7 · cpGIMP 1.76e-8 · CPDI 1.72e-8 — 노름 (식 27) 이 √ 밖에서 ÷ (N_t × N_p) 라 그림 기울기가 RMS 차수보다 ≈ 1.5 크다 (카드 산술 · [Gritton17] 식 15 의 ÷ N 과 같은 부류) → RMS 로는 CPDI · cpGIMP 2 차 · **표준 MPM 은 격자를 조일수록 커진다** (A 의 9 → 45 %).  링 MMS (원주 17–26 %) = 가장 고운 격자의 그림 오차로 CPDI 가 uGIMP 의 1/4.75 · cpGIMP 의 1/3.23 · 표준 MPM 은 네 해상도 모두 불안정.
> - **'어디까지' 의 원문 쪽 칸 (숫자 문턱 없음 · 스냅숏 영역선 판독)**: 자중 막대 (1 × 1 m · 4 셀 · 셀당 3 × 3 · g 1000 m/s²) 에서 CPDI 꼭대기 줄 영역 **×4.0** (길이 2.64 m) 로 이어짐 · cpGIMP 는 같은 ×4.1 · 이웃 줄 간격 **1.25 셀**에서 0.09 s 에 틈 (원인 = 전단 무시 · p.1446) · g 3500 에서 CPDI 는 **×15.2 · 간격 4.8 셀**에도 이어짐.  uGIMP · 표준 MPM 이 끊긴 때 · 그때의 신장은 그림이 없어 [미확인].  우리 2차 B-spline 의 '노드 하나도 공유 안 함' 은 처음 간격 0.5 dx 에서 ×6 (카드 산술 상한) — uGIMP 의 같은 상한 ×7 보다 작은 국소 신장 (CPDI 해 ×4) 의 문제에서 uGIMP 가 이미 끊겼으므로 **상한을 안전 문턱으로 쓰지 않는다**.
> - **배치 · 해상도의 한정**: 45° 돌린 계단 배치 (mesh(b)) 는 막대에서 uGIMP · cpGIMP · CPDI 모두 끊기고, 보에서는 CPDI · uGIMP · 같은 영역의 Q4 FEM 모두 틀린다 · 경계에 맞춘 평행사변형 (mesh(c)) 만 원래 답 (골 0.7 % 차) · *"if sufficient refinement is used"* 면 다 안정 (결과 미제시 · p.1448).  CPDI 기저는 FEM 보다 *"coarser"* — 같은 영역에서 2.6 s 에 0.26 m (흔들림 3.2 m 의 8 %) 갈라진다 (판독 · 카드 산술).
> - **우리에게 걸리는 것**: ① 시험 문제 셋 (MMS 두 건 + 자중 막대 — 조건 전부 인쇄 · 링 체적력 = MATLAB 기호 계산) 을 우리 2D MLS-MPM 에 그대로 → 끊기는 g · 물질점 최근접 간격 ÷ dx · F 주신장을 기록 (단계 2) — 기저가 달라 원문 값과는 모양만 견준다 ② Δt = 0.4h/C 의 C 는 **막대 파속** √(E/ρ₀) — 우리 ν 0.49 에 그대로 쓰면 P파 기준 Courant 1.66 (카드 산술) ③ CPDI 의 '멀리서도 이어짐' 은 분리 (단계 6 · R2) 를 막는 성질 → 분리는 기저가 아니라 접촉 규칙 (A′-0 · A′) · 영역 추적형을 쓰면 [Homel17] 의 domain scaling 동반 ④ 2 차 인용 정정: CPDI = **2D 평행사변형** · 평균하는 것은 대체 (Q4 보간) 기저 · '끊김 없음' 은 그 예제 한정 (mesh(b) 실패) — [Gritton17] L234 · L684 · `devaucorbeil2020_mpm_after_25_years_review` L38 의 표현과 다르다 (카드 문제로 보고 · 그 카드들은 고치지 않음).

> ⭐⭐ **2026-11-12 추가 — [Bardenhagen04] (CMES 5(6), 477–495, 2004): GIMP 원전 — MPM 보간의 일반 꼴 (가중 S̄_vp · ∇S̄_vp = 입자 특성 함수 χ_p 로 평균한 격자 형상 함수) · MPM = 델타 특수형 · contiguous particle GIMP (C¹) · 셀 넘김 잡음의 기전과 1D 크기.**
> (`papers/bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing.md` §0 · §3 · §4 · §9 · §10; ⚠ **1D 초탄성 막대** (σ = E(F − 1) · 무차원 E 10⁶ · 길이 50 · 셀 50 · 평균 변형률 2 %) — **분말 · 접촉 · 소성 · 탈압 · 2D · 3D 계산 · 실험 없음** · 시험 = 해석해 대조 (준정적 중력 기둥 식 42 · 충격 식 46) — 값 전이 금지, 식 · 기전 · 시험 꼴 · 저자 문장만)
> - **무엇**: 변분형 + Petrov–Galerkin (시험 = 격자 S_v · 시행 = χ_p) → 가중 S̄_vp = (1/V_p)∫χ_p S_v dx · ∇S̄_vp = (1/V_p)∫χ_p ∇S_v dx (식 19–20) 만 바뀌고 MPM 식의 꼴은 그대로 · 전체 질량 · 운동량 보존은 어떤 가중에서나 (식 24–25) · χ_p 가 **현재** 배치에서 분할의 합이면 균일 응력에서 내부 노드 힘 = 0 (식 31–33) — MPM 의 델타 (식 34) 는 못 지킨다.  에너지 보존 · 각운동량은 말 없음.  이름 대응 (카드 판독): 예제의 'GIMP' (폭 고정) = [Sadeghirad11] 의 uGIMP · 'Finite GIMP' (폭 추적) = 1D 의 cpGIMP.
> - **셀 넘김 잡음 (p.488)**: 텐트 기울기의 불연속 → 노드 양쪽 입자 수 차 × 입자 응력의 가짜 힘 — 준정적 기둥 W 12,000 첫 넘김에서 MPM 최대 편차 W 의 14 % (x ≈ 29) ↔ GIMP 1.7 % · W 30,000 MPM ≥ 63 % (표지 10/100 그림 밖) ↔ GIMP 2.3 % · 충격에서 MPM 교란 45–46 % 이 넘김 자리에 *"locked in"* [판독].  contiguous GIMP 의 잔류 = 응력 × (틈 · 겹침 부피 ÷ 처음 입자 부피) · 틈 · 겹침이 고르지 않게 놓일 때만.  초록의 *"eliminating"* ↔ 본문 *"reduce … substantially"* — 인용은 본문 쪽.
> - **★ 우리 2차 B-spline 과의 관계 (카드 산술)**: 식 (40) 에 l_p = L/2 (셀당 입자 1 · 폭 고정) → 3/4 − (d/L)² · ½(3/2 − |d|/L)² = **2차 B-spline** (수치 확인 차 1e-16) · 원문은 *"quadratic when only one particle is used per cell"* 까지.  우리 MLS-MPM 의 전달 가중은 이것과 같은 함수이고 내부력은 MLS 대용 기울기 (노드 옆 1.5 배 · [Hu18] 카드 §4-3) — 이 논문 식 (16) + (39) 와 꼴이 다르다.  셀당 물질점이 둘 이상이면 GIMP 틀로는 폭 L 의 겹친 상자 = 처음 배치에서만 분할의 합 (카드 추론).
> - **셀당 입자 · 격자 사다리의 함정**: C⁰ MPM 은 입자를 늘리면 큰 튐이 잦아져 전체로 더 시끄럽다 (Fig. 9 · 편차 > 2000 인 꼭짓점 2 · 7 · 11 [판독]) · 격자를 조이면 어느 크기 아래로 오차가 다시 커진다 (finite grid instability · 저속 명시적 PIC · Brackbill 1988 인용) · GIMP 는 경계 효과의 값 (≈ 0.0017) 에서 포화 · Finite GIMP 셀당 1 이 ≈ 1.8 차로 가장 빠르고 바닥은 재하 속도가 정한다 (×5 → 2.4 배 · ÷4 → 1/2.8 [판독]).  ⇒ 우리 격자 사다리 (192 · 288 · 384) 의 비수렴을 읽을 때 셀당 물질점 · 판 Mach 대조 팔을 같이 (U6 · 카드 추론).
> - **반력 · 경계**: 입자 폭을 추적하지 않으면 경계에서 질량 · 운동량이 격자로 덜 가서 바닥 응력 −5.2 % (W 40,000) · 충격 평균 응력 −1.1 % [판독] — 폭 추적 (Finite GIMP) 이면 −0.01 % · +0.06 %.  → 우리 판 반력 (wallP) 을 해석해 기둥 (측면 고정 · 중력) 에서 먼저 잰다 (단계 2).
> - **저자 권고 (p.494)**: *"it is suggested that the MPM algorithm only be used for infinitesimal deformation problems, defined in practice by the absence of cell crossings"* · 비탄성 구성식은 잡음 입력에서 이력 변수가 틀리게 진화하고 소산이 크면 발산이 감춰진다.  큰 변형 (짝 [Bardenhagen05] 의 90 % 압축 · 그 Fig. 1 반력 튐) 은 이 논문에서 시험되지 않았다 — 튐의 원인은 기전 수준에서만 넘겨받는다.

> ⭐⭐ **2026-11-12 추가 — [Nairn15] (Int. J. Numer. Meth. Engng 101, 127–147, 2015): 축대칭 GIMP — 회전체를 r–z 단면 하나로 푸는 MPM (r 가중 형상 함수 · 후프 함수 T_ip · 라디안당 질량 · 축 r = 0 영역 자르기) · 확장마다 고칠 곳 · 코드 체크리스트 9 항.**
> (`papers/nairn2015_mpm_axisymmetric_gimp_cpdi_shape_functions.md` §0 · §3 · §4 · §9 · §10; ⚠ **Neo-Hookean 가상 재료 (E 2300 MPa · ν 0.33) 원판 · 원기둥 + 텅스텐 봉 → 강 관통 (Johnson–Cook · 상수 = Anderson 외 1995)** — **3D 계산 · 3D 대조 · 계산 비용 · 구 · 누르기 · 탈압 · 접촉 계산 예 없음** · 검증 = 정확해 (균일 반지름 압축) · 지정 응력 (견인) · 남의 실험 (관통) — 값 전이 금지, 식 · 축 처리 · 시험 꼴 · 체크리스트만)
> - **무엇**: 원통 부피 적분 → S_ip = (1/(A_p⟨r_p⟩))∫ r χ_p N_i dr dz · G_ip (같은 꼴 · ∇N_i) · T_ip = (1/(A_p⟨r_p⟩))∫ χ_p N_i dr dz (식 6–8) · 내부력에 후프 항 −Σ m_p (σ^(s)_θθ, 0) T_ip (식 3) · 후프 변형률 du_r/r_p = Δt Σ v_i,r T_ip (식 14) · m_p = ρA_p⟨r_p⟩ (라디안당).  uGIMP (영역 고정) 닫힌 꼴 = 평면 + 1/(2n_i + ξ_p) 항 (식 19 · 24 · 27) · CPDI (평행사변형) 닫힌 꼴 (식 35 · 37 · 39) — 카드가 정의 적분과 수치로 대조 (차 ≤ 4 × 10⁻¹² · 3 × 10⁻⁶ · 3 × 10⁻¹⁶).
> - **★ 축 r = 0**: 영역이 축을 넘으면 형상 함수가 특이 → uGIMP 는 r = 0 에서 자름 (축 노드 · 첫 노드만 특수 꼴 · 격자는 r = 0 에 노드) · CPDI 는 평행사변형을 줄임.  원판 균일 압축 (J 16 %) 에서 축 첫 입자 J: 자르지 않은 uGIMP 6.52 · CPDI 20.12 % ↔ 자름 16.31 · 16.48 % · 평면 형상 함수 그대로 23.33 % (축 바깥 노드 거울 경계로 16.02 %) [판독] — 평면 B-spline 을 r–z 에 그대로 쓰면 축 첫 셀이 틀린다는 원문 숫자.
> - **큰 변형 · 하중 경계**: 압축 uGIMP 88 % · CPDI 약 93 % 에서 붕괴 · uGIMP 는 인장 50 % 에서 불안정 (인쇄) · 같은 1000 MPa 를 견인으로 걸면 입자 응력 991.8–1004.1 ↔ 입자 힘이면 가장자리 574.5 · 안쪽 1149.5–1203.1 MPa [판독].
> - **확장**: 접촉 법선 = r–z 면적 기울기 (부피 기울기는 V_p ∝ r 이라 틀림 · 식 55) · 축 노드 r 성분 0 · 접촉 판정 노드 면적 두 배 · 견인 = 반지름 가중 (평면 = 두께 B · 3D = 여섯 면) · 입자 힘 = 라디안당 · 명시 균열 그대로 · 축대칭 J 적분 미개발 · 열 · 확산 = 라디안당 양 + 입자 값은 노드 비율로 갱신 (외삽 = 수치 전도).
> - **우리 쪽**: U1 (구 하나 압축) · U3 (구–블록) 은 축대칭 문제 → 축대칭 판이면 2D 비용으로 3D 회전체를 푼다 — 단 기하 · 하중 · 경계 · 접촉이 다 축대칭이고 축 처리가 전제 · 원 논문은 3D 와 견주지 않았다 (카드 추론).  MLS-MPM 의 축대칭 꼴은 없다 (평면 uGIMP l_p = 1 = 2차 B-spline 이라 식 19–21 의 l_p = 1 판이 r 가중 후보 — 카드 산술).

> ⭐⭐ **2026-11-12 추가 — [Steffen08] (CMES 31(2), 107–127, 2008): MPM 구현 선택 (기저 함수 · 매끈함 길이 · 운동학 경계 처리) 의 오차 · 안정 분석 — Uintah 무리 (`gritton2017_…` ref. [34]) 의 수치 검증 원전 · 선형 · 2차 B-spline · uGIMP · cpGIMP 를 합성곱 하나로 · 노드 적분 도약 오차 · 경계 기하 오차 O(h) · 1D · 3D 제조해 (MMS) 수렴.**
> (`papers/steffen2008_mpm_implementation_choices_gimp_bspline_boundary.md` §0 · §3 · §7 · §8; ⚠ **무차원 탄성 neo-Hookean 동역학** (E 10⁴ · ρ₀ 1 · 1D ν 0 · 3D 축 정렬 ν 0.3 · 변위 진폭 A 0.02 · 0.05 = 변형 ±12.6 · ±31 % [카드 산술]) — **분말 · 접촉 · 소성 · 압밀 · 탈압 · 2D 계산 · 실험 없음** · 3D 는 축 정렬 한 꼴 (*"not … representative of general material deformations"* p.16) — 값 전이 금지, 차수 · 기전 · 시험 꼴 · 저자 문장만)
> - **무엇**: 기저를 조각 상수 함수의 합성곱으로 다시 써 (식 19 · 31) **l = h 면 2차 B-spline · l = 0 이면 선형 · l = l_p⁰ 면 standard GIMP** (p.10) · 노드 적분 오차 = 합성 중점 O(Δx²) + 도약 C[[f^(p+1)]]Δx^(p+2) (앞 논문 결과 · p.11) → 선형 기저 ∇φ 불연속 = O(Δx) · uGIMP 는 입자 폭 Δx > l 이면 꺾임 둘을 걸쳐 O(Δx) (식 40) · Δx < l 이면 O(Δx²) (식 41) · 단일 노드 상수 응력 시험 (식 42 · 노드 힘 = 0 이어야 · 고른 간격은 초수렴이라 국소 불균일 간격으로).  갱신 순서는 식 (1)–(10) 으로 **인쇄만** (갱신된 격자 속도로 F · 입자 속도 = FLIP 증분) — 순서별 오차는 Bardenhagen 2002 · Wallstedt · Guilkey 2008 로 넘김 (둘 다 카드 없음).
> - **수렴 (1D 막대 MMS · RMS [판독])**: 선형 4 PPC 는 16 셀 뒤로 수렴하지 않고 오차가 ×6.9 커진다 · 2차 B-spline 주기 · 경계 수정 Dirichlet = 2 차 (6 PPC 512 셀 3.7 × 10⁻⁶) · **extra (ghost) node Dirichlet = 1 차 (이웃 차수 0.90–1.18)** · 고정 4 PPC 는 128 셀 뒤 오차가 다시 커진다 (×2.55 · 원문 "plateau") · 6 PPC 면 512 셀 오차 39 배 낮음.  3D (Max [판독]): cpGIMP 2.13 · 2.04 · 1.54 · 주기 B-spline 2.37 · 1.68 · 1.00 · 대칭 B-spline 1.47 · 1.04 · 0.91 [카드 산술].
> - **★ 경계 처리 (우리 판 · AM 마스크와 같은 부류)**: Dirichlet = 덮어쓰기 · 경계 가속도 = 0 또는 식 (30) a_i = (v_i^{k+1} − v_i^k)/Δt (투영 속도 → 처방 속도의 힘 · UCF 의 선택 · 둘 차 *"very subtle"*) · 대칭 = 법선 0 + extra node 는 맞은편 값의 음수 · **경계 기하 오차 최대 h (선형) · 3h/2 (2차 B-spline) · 2h (3차) · h + l/2 (uGIMP)** (p.13) · 주기 · 경계 수정 B-spline · cpGIMP 는 피한다 (경계 = 격자선일 때).  우리 판 (`k * dx > wall_z` 노드에 판 속도) · AM 마스크 (AM 안 노드 0) 는 extra node 까지 처방하는 Dirichlet 부류 [`hu2018_…` L515–L516 · 카드 추론] → 경계 근처 1 차 예상 · 크기 감각 3h/2 = 0.21 µm (dx 0.141 µm · n_grid 384) = 두께 30.28 µm 의 0.70 % ≈ 기공 0.6 %p · SE 지름의 21 % [카드 산술 · 상한 감각 · 측정 아님].  우리 wallP = Σ m_i (v_i − V_판) 는 식 (30) × 질량의 합과 같은 꼴 [카드 해석].
> - **★ 우리 2차 B-spline · 방향당 2 PPC 와의 관계**: 2차 B-spline = uGIMP 의 l = h → 입자 폭 h/2 < l = 식 (41) 의 2 차 쪽 · Fig. 8 의 2 PPC · l = h 는 CFL 0.8 에서 정상 [판독 · 1D 유추] · 안정 CFL 끝 ≈1.2 (l = h · 1D ν 0) ↔ 우리 dt = 0.4 dx/√M 은 M 이 막대 E 면 ν 0.49 P파 기준 1.65 [카드 산술 — M 의 뜻 확인 필요] · MLS 대용 기울기 · APIC 는 이 논문 (∇φ · FLIP 증분) 과 달라 **값은 우리 코드로 다시 재고 차수 · 기전만 옮긴다**.
> - **2 차 인용**: `gritton2017_…` L86 · L91 · L349 · L358 = 원문과 맞다 · `stomakhin2013_…` L64 의 'Steffen et al. 2008' 3차 B-spline 식은 이 논문에 없다 (같은 해 IJNME 논문일 가능성 · 확인 필요) · `bardenhagen2004_…` 의 "l_p = L/2 ⇒ 2차 B-spline" 산술이 이 원문 *"Choosing l = h would give quadratic B-spline"* (전폭 규약) 으로 확인된다.

> ⭐⭐ **2026-11-12 추가 — [Guilkey03] (Int. J. Numer. Meth. Engng 57, 1323–1338, 2003): 암시적 MPM (격자 변위 증분의 Newton 반복 + 사다리꼴 · 일관 접선) — 준정적 = 질량 행렬 · 관성항 빼기 · 2D 초탄성 빌릿 50 % 압축이 NIKE3D (암시 FE) 와 2.1–2.5 % · 명시 MPM 은 6.7 % · 최대 응력 14 % 벗어남 · 걸음당 CPU 309 배 ↔ 걸음 70 배.  [Bardenhagen05] 가 '비싸고 연구 중' 이라 가리킨 자리 (명시를 천천히 돌리는 것의 대안과 그 비용).**
> (`papers/guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison.md` §0 · §0-1 · §3 · §4 · §7 · §8; ⚠ **가상 초탄성 한 덩어리 2D** (빌릿 μ 0.6 · κ 6 MPa · ν 0.45 · ρ 10 g/cm³ · 평면변형률 · 붙은 강체 판 / 원판 μ 72 · κ 102 GPa · 평면응력) — **분말 · 압밀 · 기공 · 소성 · 탈압 · 3D 계산 · DEM 없음** · 비용 = 2003 년 SGI Origin 200 한 프로세서 · 그 코드의 값 — 값 전이 금지, 방법 · 비용 구조 · 저자 문장만)
> - **무엇**: 격자 계산 = FE 조립 (물질점 = 적분점 · *"If the grid was not reset after each time step, the approach would be exactly the same as the FE method"* p.7) → KK·du = Fext − Fint − M·a := Q (식 11) 를 Newton 으로 · KK = Kmat + Kgeo + (4/dt²)M · 수렴 = 변위 · 에너지 두 기준 (식 13 · 허용치 미인쇄) · 사다리꼴 (식 14–16) · F_p(t+dt) = (∇u_p + 1)F_p(t) · 이력 변수 자리 · 압축성 neo-Hookean (식 20) 의 공간 탄성 텐서 (식 21) = 일관 접선.  준정적 = Step 2 의 (4/dt²)M 과 Step 3 의 관성항을 뺌 (p.7).
> - **수치 (인쇄)**: 정적 가로 변위 7.38 ↔ 7.23 cm (FE · 2.1 %) · 동적 (판 50 cm/s = V/c_P 0.019 [카드 산술]) 7.44 ↔ 7.26 cm (2.5 %) · 최대 유효 응력 4.3 % · EMPM 7.94 cm (IMPM 보다 6.7 % · 응력 14 %) · dt 7 × 10⁻⁵ ↔ 5 × 10⁻³ s (> 70 배 · 암시 = 판이 걸음마다 반 칸 · 셀을 뒤집으면 Newton 발산) · 걸음당 0.39 ↔ 121 s (309 배) → 이 예 끝까지 ≈4.3 배 느림 [카드 산술] · 셀당 입자 2 × 2 = 30 % 넘어 수렴 실패 · 4 × 4 개선 · 다물체 접촉 틈 '두 칸까지' (p.10).
> - **★ 우리에게 걸리는 것**: ① 같은 Mach 대 (0.019) 에서 관성이 바꾼 변위는 FE 0.4 % · IMPM 0.8 % 인데 명시 MPM 의 벗어남은 FE 대비 9.4 % [카드 산술] — 우리 real_14 Mach 0.0306 → 0.01 σ +4.8 % · Lee 침대 Mach 0.03 → 0.01 정착/목표 +9 % (CLAUDE.md) 를 '관성' 으로만 읽지 말고 정적 기준 해 (U1 빌릿 FE 7.23 cm · 작은 암시 · 해석해) 로 물리 · 수치를 가른다 ② '암시로 바꾸면 빨라진다' — 걸음 비 1/(2 · Mach · C) (이 논문 값으로 71 재현) 가 우리 Mach 0.01–0.03 · C 0.4 [M 의 뜻 미확인] 에서 42–125 < 비용 비 309 · 3D 강성 행렬 ≈165 GB (삼선형) – 760 GB (2차 B-spline) @ n_grid 384 [카드 산술] → 지금 크기에서는 서지 않는다 · 값을 하는 자리 = 관성 없는 기준 해 · AM 을 물질로 넣을 때의 CFL ③ 다물체 장 접촉 틈 '두 칸' → 후보 A′ (입자마다 장) 의 SE–SE 사이 수치 틈 = 기공 과대 위험 · 단계 0 · 3 의 결과 전 항목 ④ 후보 B ↔ A′: 저자 — 같은 계산에서 NIKE3D 가 *"much shorter"* · MPM 의 이점은 *"extreme deformation and contact"* (p.14–15).
> - **2 차 인용**: `bardenhagen2005_…` L253 · L299 · L519 (*"expensive … area of algorithm research"*) = 이 원문의 비용 진술과 같은 방향 (숫자 옮김 없음) · 단 이 논문은 삼선형 **표준 MPM** 이라 Bardenhagen 2005 의 *"for GIMP methods"* 귀속은 원 논문의 범위 표현 · `steffen2008_…` L102 = 맞다.

> ⭐⭐ **2026-11-12 추가 — [Steffen10] (Int. J. Numer. Meth. Engng 82, 1207–1243, 2010): MPM 의 공간 · 시간 오차를 떼어 내 균형 맞추기 — moving-mesh MPM (격자 넘김 없는 진단판) · 시간 도약 오차 O(Δt²) · 노드 적분 오차의 누적 (전역 ∝ α^k · Δt 무관 바닥) · 한 걸음 국소 오차로 c₁ · c₂ → 균형 Δt = C·h / C·√h.**
> (`papers/steffen2010_mpm_space_time_error_balance_moving_mesh.md` §0 · §0-1 · §3 · §7 · §8; ⚠ **1D 탄성 neo-Hookean 주기 막대 제조해 (E 10⁴ · ρ₀ 1 · ν 0 · A 0.05 · 0.1) + 비물리 단순 문제 둘** — **알갱이 · 접촉 · 소성 · 압밀 · 탈압 · 2D/3D 계산 · 실험 없음** · 'particle' = 물질점 · 값 전이 금지, 오차 모형의 꼴 · 시험 절차 · 기저 / PPC / Δt 규칙의 방향만)
> - **무엇**: Lawson 외 [18] 의 모형 v^{k+1} = v^k + (a^k + c₁h^p)Δt + c₂Δt^q (식 1) — 공간 오차가 가속도에 섞여 시간 갱신에 붙는다 → 명시 중심차분 (국소 O(Δt³)) 에서 c₁h^p = c₂Δt² 가 균형 → **Δt = √(c₁/c₂)·h** (2 차 공간 · moving-mesh · 2차 B-spline · 식 124) · **√(c₁/c₂)·√h** (선형 기저 standard MPM · 식 128).  standard MPM 의 Forward-Euler 절차 (식 18–22) 는 입자 속도를 반 걸음 앞으로 초기화하면 그대로 엇갈린 중심차분 (식 23–27 · p.1214).
> - **갈라 재는 법**: ① moving-mesh MPM (참조 배치 · F_p = I + Σ∇₀Φ_i u_i · PK1 내부력 · 식 44–45) 으로 노드 적분 오차를 시간 불변 · 격자 넘김 0 ② 고정 조각 선형 속도장 → 도약 오차 ≤ ¼[(∂v/∂x)v_p + a_p]Δt² (식 82 · 표 I 계산/추정 0.65–0.81) ③ 불연속 g(x) 중점 적분 → 걸음당 ε = Cαγ(t) (α = Δx/h = 1/PPC) 누적 E_q = ½TCα^kΔt + ½T²Cα^k (k = 1 선형 · 2 B-spline · 식 112–113 · 둘째 항 Δt 무관) ④ 한 걸음 국소 오차 (안정 조건 없음 · p.1235) 로 c₁ (1024 셀 가속도 L2 1.7895×10⁻² → 1.8764×10⁴) · c₂ (Δt 10⁻⁴ 속도 1.1277×10⁻⁵ → 1.1277×10⁷) → 2048 셀 균형 1.9917×10⁻⁵ (moving-mesh 선형) · 5.1196×10⁻⁵ (standard 선형) · 원문 *"precisely"* — 판독 점근선 교차 −2.3 % · **+38 %** (카드 판독 · 산술).
> - **★ 권고 (§7–8)**: 균형 Δt 가 안정 한계보다 *"much higher"* (CFL = cΔt/h 로 4.1–10.5 · 카드 산술 · CFL 식 미인쇄) → *"time-steps near the stability limit are sufficient in most cases"* · *"running with a time-step significantly lower than the stability limit has no effect on reducing the temporal errors further"* · 선형 기저 + 고정 PPC 면 격자를 조여도 오차가 줄지 않는다 (그림 13a: 최소 뒤 128 → 1024 셀 3.0–9.5 배 커짐 [판독]) → PPC 를 격자와 함께 (1D 물질점 O(N²) · *"prohibitive"*) · 2차 B-spline 이 적분 오차를 α → α² · 표 II: B-spline 64 셀 · CFL 0.9 = RMS 8.39×10⁻⁵ · 0.50 s ↔ 선형 128 셀 · CFL 0.1 = 2.21×10⁻² · 9.62 s.
> - **우리 쪽 (카드 추론)**: 우리 MLS-MPM 은 같은 2차 B-spline · 방향당 2 PPC · Courant 0.4 [`hu2018_…` L498 · `homel2017_…` L499 · `gritton2017_…` L538] — 힘 식 (MLS) · 전달 (APIC) 이 달라 상수는 안 온다.  쓸 것 = ① 1D 막대로 공간 (한 시각 가속도 L2) · 시간 (한 걸음) 오차를 따로 재는 단위 시험 ② 압밀 침대에서 Courant 계수만 반으로 줄인 팔 (판 Mach · 격자 · PPC 고정 — 이 논문대로면 정착 기공 · wallP 불변 · 속도 사다리의 변화는 재하 속도로 읽는다) ③ 격자 × PPC 엇갈린 사다리 (우리 격자 사다리의 겉보기 차수 ≈0.10 [우리 기록] 이 기하 해상인지 고정 PPC 적분 바닥인지).
> - **원문 안 어긋남 (인용 때 표지)**: Δt₀ = 0.01 (p.1224) ↔ 표 I · 그림 6 이 맞는 값 10⁻³ · 't = 0.2122·C' ↔ '/C' · '∫g dx = 0' ↔ 식 (87) 값 J/12 · 참고 [22] DOI = [11] 의 DOI · 참고 [12] 권 32(2) ↔ 정본 `steffen2008_…` 31(2) (카드 산술 · 대조).  2 차 인용 `gritton2017_…` L91 ([32–37] 묶음) = 원문과 맞다.

> ⭐⭐ **2026-11-12 추가 — [Cummins02] (J. Comput. Phys. 180, 506–548, 2002): 입상체 MPM (알갱이마다 격자 속도장 · [Bardenhagen00] 의 다물체 접촉) 의 암시적 θ = ½ 판 — 행렬 없는 inexact Newton–Krylov (GMRES · 유한차분 야코비 곱 · 가중 Jacobi) · 1 차 부피 가중 접촉 · 에너지법으로 암시 = L2 안정 (걸음 크기 무관) ↔ 명시 도약은 아님 · 유한 격자 불안정 제거.  [Bardenhagen05] 가 [Guilkey03] 와 함께 '비싸고 연구 중' 이라 가리킨 자리의 행렬 없는 갈래.**
> (`papers/cummins2002_implicit_mpm_granular_newton_krylov.md` §0 · §0-1 · §3 · §7 · §8; ⚠ **2D 동역학 · HMX 근사 · 광탄성 원판** (탄성 알갱이 벽 충돌 100 m/s · 원판 5 개 응력파 · 370 알갱이 J2 전단 330 %) — **준정적 압밀 · 기공 · 하중 몫 · 탈압 · 3D · CPU 시간 없음** — 값 전이 금지, 방법 · 규칙 · 함정 · 저자 문장만)
> - **무엇**: 알갱이 = 탄소성 연속체 (J2 반경 귀환 · 선형 경화) · 알갱이마다 격자 속도장 · 침투 금지를 질량중심 속도와 비교 (알갱이 수에 선형 · *"no more than two grains are in contact at any given time"*) · 법선 −∇ρ_g · Coulomb µ′ 상한 · 결합 / 떨어짐 (σ_bond) · 부피 가중 (한 셀 떨어지면 0 · 1 차 정확 · *"smaller effective grain size"*) · 벽 = v 를 지정한 같은 접촉 제약 · 미지수 = 알갱이별 노드 목록을 이어 붙인 속도 (식 91–95) · 잔차 질량 가중 (알갱이 가장자리 노드 질량이 자릿수로 작다) · 허용치 10⁻⁶ · ε 10⁻³ · γ 10⁻³ · Newton 5–20 · Krylov 5–10 · WJ w 0.67 × 2 번.
> - **수치 (인쇄 · 판독)**: 탄성 알갱이 (17 × 17 · R 50 µm · U₀ 100 m/s = Mach 0.030 [카드 산술]) 명시 α 0.25 총에너지 2 µs 에 ×14.5 [판독] · 가장자리 떨어져 나감 (α 1.0 이면 더) ↔ 암시 '≈7 %' (판독 처음→끝 +16 %) · 탄성 에너지 쌓임 ≈1/100 · 블록 파속 해석해 대비 3 % (둘 다) / 원판 5 개 (지름 32 칸) 암시 에너지 1 % 안 (판독 −0.56 %) · 명시 +7.9 % · 고주파 잡음 · 측정 P파 ≈2.5 × 10³ (설정 2.133 × 10³ m/s) / 370 알갱이 전단 (지름 8 칸) 평균 주응력차 명시 46.02 ↔ 암시 25.55 MPa (상한 2/√3 σ_y = 346 MPa) / 표 I (64 × 64) 전처리 없음 Newton 4249 · 선형 42490 → WJ 1 층 1724 · 6727 → 여러 층은 이득 작음 (접촉 거리 ∝ Δx) / 걸음 ≤ 10 Δt_exp (조건수 · *"currently unclear"*) · 걸음당 변형 < 1 % (= µ·1 % ≈ 0.25 σ_y) · CPU 시간 미인쇄.
> - **★ 우리에게 걸리는 것**: ① 같은 Mach 대 (0.03) 명시 도약의 거짓 에너지 · 잔류 응력 — 우리 MPM 은 에너지 장부 (식 85 꼴) 를 적지 않는다 → Mach 사다리 (real_14 σ +4.8 % · Lee 침대 정착/목표 +9 % · CLAUDE.md) 의 수치 몫을 먼저 잰다 · 유한 격자 기준 U/√(λ/ρ) < 0.4 (선형 b-spline) 에 우리 판 속도가 든다 [카드 산술 · 우리 코드는 2차 B-spline · APIC 라 측정 항목] ② 후보 A′ 의 3D 저장 = 알갱이별 노드 목록 → real_14 어림 5.3 × 10⁷ 미지수 · GMRES ≈5.5 GB [카드 산술] (강성 행렬 165–760 GB 의 벽을 피함) · 첫 검사 = 한 노드 세 알갱이 이상 · 공통 법선 오차 · 접촉 시작 거리 (dx = SE 지름의 14 %) ③ '변형 1 %' 는 HMX 의 µ·Δε ≈ 0.25 σ_y → 우리 연화 SE 면 14.6 % · 조건수 벽 ≤ 10 Δt_exp (P파 Courant 2.5 ≈ 우리 걸음의 6 배) 가 먼저 묶는다 → 우리 Mach 에서 암시의 값은 속도가 아니라 정확도 [카드 산술] ④ 벽 = v 지정 접촉 (자유 분리 · 마찰) → 탈압에서 판이 떨어지는 계산의 꼴 (우리 판은 분리 없음 · `hu2018_…` L516).
> - **2 차 인용**: `bardenhagen2005_…` L253 (*"expensive … algorithm research for GIMP methods"*) = 원 논문 문장 그대로 (이 논문은 선형 b-spline 표준 MPM · 비용 숫자 없음) · `guilkey2003_…` L127 · L274 ('1 % 로 제한' · '10 배 넘으면 해 없음') = Guilkey 원문의 요약 — 이 원문은 1 % = 스스로 둔 정확도 규칙 · 10 배 = 조건수 나쁨 + 걸음 반 (바로 그 10 Δt_exp 로 원판 · 전단을 끝까지 풀었다) · `guilkey2003_…` L350 서지 = 같음.
> - **원문 안 어긋남 (인용 때 표지)**: 표 VI λ 1.136 × 10⁸ (표 II 11.36 GPa · [38] 체적계수 11.4 GPa) · 이름 없는 'ν 0.3' = 마찰 계수로 읽힘 ([38] µ 0.3) · 식 (54) 분모 ω̂ · Δṽ ≡ 0 ([38] 식 21 은 n̂) · 그림 11 의 R · V 단위 (cm · cm/µs 값을 m · m/s 로) · 측정 P파 +17 % 설명 없음.

> ⭐⭐ **2026-11-12 추가 — [Sulsky94] (Comput. Methods Appl. Mech. Engrg. 118, 179–196, 1994): MPM 의 원전 — 이력 의존 (소성) 상태 (소성 변형률 · 경화 변수) 를 물질점에 싣고 운동량은 매 걸음 다시 까는 격자에서 푼다 · 한 속도장 = 특별한 알고리즘 없는 no-slip 접촉.**
> (`papers/sulsky1994_mpm_particle_method_history_dependent_materials.md` §0 · §0-1 · §3 · §7 · §8; ⚠ **작은 변형 rate 꼴 · 2D 평면 변형 · 구리 탄성 원기둥 + 무차원 탄성 / von Mises 원판 · 막대 충돌** — **압밀 · 분말 · 알갱이 · 마찰 · 탈압 실험 · 3D 계산 · 실험 대조 없음** · 'particle' = 물질점 · 'MPM' 이름 0 회 · 값 전이 금지, 뼈대 · 접촉 성질 · 시험 꼴 · 인용 문장만)
> - **무엇**: 초록 — 이력 의존 구성식이면 물질점을 따라가야 하는데 Euler 는 어렵고 순수 Lagrange 는 *"mesh lockup or entanglement"* · 재격자화는 *"interpolation must be performed for history dependent variables, a process which can introduce errors"* (p.179) → PIC/FLIP 의 입자를 물질점으로 읽어 구성식 · 이력 변수를 물질점에서 (p.180 · Step 5) · 운동량은 FE 꼴 혼합 약형 (3.2) 으로 격자에서 · 점 질량 ρ = Σ M_P δ[x − X_P] (3.4) · S_Pi = N_i(X_P) (3.7) · 일관 → 행 합 대각 질량 · FLIP 가중 최소제곱 [m]{v} = [S]^T[M_D]{V} (4.3) · 12 단계 (6.1–6.7) · 섞인 셀 자동 (*"the appropriate constitutive equation is invoked no matter how many or what kind of material points are located within a single element"* p.195).
> - **수치 (인쇄)**: 원기둥 기본 모드 표 1 — s · h 를 함께 반으로 (지름당 셀 15 · 30 · 60 [카드 산술]) → ω^d 0.97 · 0.99 · 1.00 · γ 0.121 · 0.0126 · 0.0041 · 회전 51 × 51 노드 · 628 걸음 오차 *"neglible"* (수치 없음) · 탄소성 원판 von Mises c₁ = 100 (0.1E) · c₂ = 400 (E 1000 · 무차원).  [판독] 탄성 원판 충돌 총 에너지 −4.3 % · 운동량 크기 비 0.93–0.94 · 탄소성 −46 % · 0.64 · 탄성 ↔ 경화 −32 %.
> - **★ 우리에게 걸리는 것**: ① 우리 scaffold 의 SE–SE · SE–AM 붙음 = 이 논문이 이름 붙인 한 속도장의 성질 (*"Because the velocity field is forced to be single valued, the algorithm is actually one of no slip"* p.180 · *"no sliding occurs along the impact surface"* p.195) — 열린 문제 *"relaxation of the no slip condition"* (p.195) = 후보 A′ (Bardenhagen 2000) ② [판독 · 카드 산술] 두 원판의 상호작용은 재료가 닿기 **≈1 셀 앞** (틈 0.75–1.2 h) 에서 시작 → 셀 아래 틈 (≈0.14 µm @ n_grid 384) 을 기공 · 피복 판정에서 '열림' 으로 세지 않는 한정 ③ *"residual plastic strains can prevent the elastic strain (and stress) from achieving a zero state even in the unloaded condition"* (p.191) — 단계 6 의 인용 문장 (탈압 뒤 잔류 탄성 에너지 = 진동 몫 + 잔류 응력 몫) ④ 정식화는 작은 변형 rate 꼴 (ė = D · 객관률 없음 [카드 해석]) — 우리 F · SVD · Hencky J2 와 다르다 → '이력 변수를 물질점에' 라는 구조만 인용 · c₁ (일축 항복 응력) ↔ 우리 σ_y (Hencky 문턱 · 일축 압축 0.318 GPa) 정의 차.
> - **원문 안 어긋남 (인용 때 표지)**: ρ = 8.92 'kg/m³' (8920 이어야 sω^e 0.35) · ω^e 1.73 × 10⁶ 'Hz' (rad/s 로 읽힘) · h '0.80 cm = 0.133R' (0.08) · 그림 3 캡션 h 0.8 · '0.' · 0.2 cm · (6.3) 의 {v}^{k+1} (Step 2 의 {v*}) · Smolarkiewicz [8] / [9] · 'Benson' ↔ 목록 'Bensen' (카드 산술 · 대조).  2 차 인용: 가리킨 카드 `bardenhagen2005_…` L278 계보 = 원문과 맞다 (Harlow 1963 ↔ 이 목록 1964 · 판정 불가) · `klar2016_…` L64 'F 저장' 은 이 원문이 아니다 (작은 변형 · F 없음) · `nairn2015_…` L624 의 '179–186' ↔ 원문 179–196.

> 2026-11-12 추가 — `kodama2020_high_pressure_insitu_xct_sulfide_se_voxel_simulation` — 층③ (입자 형상 변화) 의 **황화물 실측 그림 (3D · 누른 채)**: 75–150 µm Li₆PS₅Br 이 8.4 → 31.4 MPa 에서 **부서지고** (*"crushed"*) 조각이 틈을 메워 103 MPa 에서 경계가 1.62 µm 복셀로 안 보이며 감압해도 유지 (Fig 3b · 4b · p.5) — 소성 흐름만이 아니라 **파쇄** 가 큰 SE 의 첫 기전 (우리 MPM 에는 파쇄가 없다 · R6 · SE 쪽 R7).  계산은 압밀 역학이 아니다 (영상 기반 전도뿐) — 저자: *"for high-accuracy numerical simulation of solid electrolyte compression, nonlinear numerical simulation is required"* (p.5) · DEM 한계 진술 없음.  ⚠ 원문 '유효 영률 25–250 MPa' (분말 할선) · '감압 25 GPa' (해상도 밖) · '0.2 % 내력 40 MPa' (출처 없음) 는 우리 E_eff · σ_y 의 근거로 쓰지 않는다.

> 2026-11-12 추가 — `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` — 층③ 의 **LPSCl 실측 (3D · 누른 채 · ≤ 510 MPa)**: 치밀화 = **큰 2 차 입자 파쇄** (개수 > 30 µm 4424 → 2865 · < 10 µm 3555 → 10,241 · 10–30 µm 5787 → 14,011 · 76.2 → 510 MPa) + **재배열** (30 분 유지 중 σ 그대로인데 PSD 이동) + 입계 접촉 개선 · 큰 입자의 **형상 (Sneed–Folk) · 회색값 밀도 불변** (입자 안 치밀화 없음) — 저자: *"cold sintering … only reorganizes the particles"* · 18 배 연화 (frame [2]) 가 뭉친 기전 (재배열 · 미세 파괴) 의 실측 사례.  ⚠ '입자' = 결정 ≈50 nm 응집체 (수십 µm) → 응집체 해체이지 단결정 파괴가 아니다 · 우리 DEM · MPM 모두 SE 파쇄가 없다 (Auerbach = AM 쪽) · 겉보기 다이 접선 강성 0.81 → 3.15 GPa (76 → 510 MPa) [카드 산술] 은 우리 E_eff 1.35 GPa 와 같은 양이 아니다.

> 2026-12-27 추가 — `zhao2022_lgps_particle_size_chemomechanical_failure_lithiation_insitu_sem` [Zhao22LGPS] (J. Zhao · C. Zhao · … · F. Ding · J. Huang, *Nano Lett.* 22, 411–418 (2022) · DOI 10.1021/acs.nanolett.1c04076 · in situ FIB-SEM + FEM + 에너지 균형 식 · DEM 0) — **"3 µm 위는 부서지고 1 µm 아래는 견딘다" 는 LGPS 가 Li 와 반응해 부피가 약 50 % 늘 때의 문턱이다.  LPSCl 을 누를 때의 문턱이 아니다.**
> · 원문: 3 µm 위 부서짐 · 1–3 µm 금 · 1 µm 아래 *"cracks barely formed"* (p.414).  Fig. 2m 을 읽으면 [판독 29 개] 부서짐 9 · 금 13 · 없음 7 이고, 경계는 선이 아니라 0.85–1.0 µm 와 2.6–3.05 µm 의 띠다.  Fig. 4c 는 ≈2.3 µm 입자가 부서진 조각의 크기도 실어, 부서진 쪽의 아래 끝은 그만큼 내려갈 수 있다 [판독].
> · 누름과의 관계: 인듐을 씌운 탐침으로 30 µm 입자 하나를 무른 Li 에 눌러도 금이 없었고 (*"compression did not fracture the LGPS particle"* p.412), 탐침을 옆에 댄 20 µm 입자 하나도 비슷하게 깨졌다 (p.412–413).  10 µm 이하 입자도 눌러 붙이고 전위를 건 때 (0 s) 의 사진에는 금이 없지만 [판독], 누름을 뺀 대조가 없어 문턱에 탐침 힘의 몫이 섞였는지는 모른다.  문턱 식에 바깥 압력 항이 없고, 탐침의 힘과 펠릿을 만든 압력은 값이 없다 → 누를 때의 파쇄 문턱은 이 논문에 **없다**.
> · 모형: 0.87 µm (막대) · 1008 nm (구) 는 α = 15 를 부서진 조각의 크기에 맞춘 뒤의 값이라 독립 예측이 아니다.  3 µm 경계는 관찰뿐이다.  원문이 쓴 K_IC 0.34 MPa·m^½ 는 70Li₂S–30P₂S₅ 유리의 값이다.
> · 우리 쪽 [재료 · 하중 · 둘레 (진공 속 낱알) 가 달라 판정 안 함]: 지름 1.0 µm (r_SE 0.5 µm) 는 이 반응 문턱의 띠에 걸쳐 있다 → "협동 변형 구간 안이라 안 깨진다" 의 근거로 쓰지 않는다.  누를 때의 파쇄는 이 층③ 의 `kodama2020_…` · `korjus2025_…` 줄과 `faka2026_…` (LPSCl D50 20 · 40 µm 는 0.76 GPa 위에서 꺾임 · 4 · 11 µm 는 1.5 GPa 까지 꺾임 없음) 로 말한다 → 지름 1 µm · 300 MPa 인 우리 침대에 SE 파쇄 규칙을 넣을 근거는 지금 없다.
> · ⛔ 인용할 때 원인 (Li 와의 반응 팽창) 을 떼지 않는다 · ⛔ 본문의 "부피 14 %" 는 길이다 (부피 ≈50 %) · ⛔ 입자 크기의 정의 · 시험 수 · 반응한 정도 [미확인].  DEM 한계 · 소성 · 제조압을 뺄 때: 말 없음.

> 2026-11-12 추가 — `park2025_high_loading_cathode_cam_ratio_coordination_chemomechanics` — **XCT 2D 단면 (≈260 × 260 µm = 0.65 µm 복셀 400²) 위 선형 탄성 + 확산 변형 (Ω c_max / 3 = 선 3.5 % [카드 산술]) 응력** — 소성 · 파괴 · 접촉 · 압밀 이력 없음 (방전 0 % = 무응력 · SI 그림 S2) → 색 막대 ±5 GPa · σy > 2 GPa 면적 인장 0.25 → 1.23 → 2.42 % · 압축 1.73 → 2.90 → 3.98 % (CAM 70 → 80 → 85 wt% · 세 단면 평균 · 그림 3h 벡터 판독).  우리 MPM (J2 · σ_y 0.30 GPa) 의 SE 응력과 **같은 표에 넣지 않는다** (탄성 상한 · 사이클 고유 변형 ↔ 압밀 · 2D).  가져올 것 = 방향 ("AM 비율 ↑ → 고응력 면적 비선형 ↑") · 보고 꼴 (세 단면 평균 ± 표준편차) · 반면교사 둘 — ① 맞닿은 AM 을 한 상 영역으로 붙여 두면 'AM–AM 목 응력' 의 크기가 붙음 가정에 묶인다 (후보 A′ 가 접촉 열림으로 가를 수 있는 자리) ② 압밀 · 탈압이 남긴 잔류 응력 · 접촉 상태를 사이클 응력의 출발로 쓰지 않았다 (우리 단계 6 이 줄 수 있는 것).  ⚠ 인쇄된 확산 변형 c_max(1 − c/c_max)Ω/3 는 리튬화 때 수축 ↔ 본문 '리튬화 때 팽창' · 공극/탄소 물성 (*"Table S1"*) 이 SI 에 없다 · 단면 260 µm > 양극 두께 ≈37–48 µm [카드 산술] → 면과 나란한 단면에 '위아래 = 적층압' 을 건 셈 [카드 해석].

> 2026-11-12 추가 — `koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb` (Koerver 외, Energy Environ. Sci. 11, 2142–2158, 2018 · 실험 + 0D/1D 선형 탄성 · DEM 없음) — **SE 소성을 '무시했다 · 앞으로 고려해야' 라고 적은 화학-기계 원전**: *"(and plasticity; here ignored in the estimates)"* (p.2149) · *"plastic deformation is slow and perhaps not effective enough. Therefore, stress changes will always occur"* (p.2151) · *"plasticity of the solid–electrolyte has to be considered in future studies"* (p.2152) · 우회 = SE 를 모든 면 구속 유체처럼 (Δp = −ε_vol K · Reuss 직렬 균질화 E_cell 30.2 · K 21.8 GPa · 맞춘 값 0).  고정 틀 (≈ 60 MPa) 에서 CAM 만의 사이클 응력 변화 ≈ 0.6 × 10⁵ Pa = 0.06 MPa (그림 축 · 본문 '+0.6 MPa' 는 10 배 오기 · 표 S4 −0.06 MPa) · Li 음극 ≈ 15 × 10⁵ Pa [판독].  우리 쪽 함의: 고유변형 (사이클 부피 변화) 응력은 변형 제어 → σ ∝ K 라 DEM 연화 강성 (E 1.35) 으로는 ≈ 20 배 넘게 작게 나온다 [카드 산술] · MPM 은 K 25.5 ≈ 실물이라 정수압 자릿수는 선다 — 사이클 응력을 DEM 에서 읽지 않는다.  ⚠ SE = β-Li₃PS₄ · LGPS (LPSCl 은 표 1 이론 탄성 한 줄) · 탈압 (가압 해제) 실험 없음.

> 2026-12-01 추가 — 앞 논문 `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` [Koerver17] (같은 그룹 · NCM-811 / β-Li₃PS₄) 은 B-Rint ② 절 — 첫 충전 뒤 NCM 이차 입자 둘레 틈 · SE 쪽 음각의 해체 SEM 관측 (수축이 남긴 틈의 정성 흔적 · 수축률 · 실접촉 면적 수치는 없다) 과 양극 쪽 저항 증가 ≈ +140 Ω (화학 몫과 나누지 못함).

> 2026-12-18 추가 — `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` [Liu23Vol] (Liu · Pu · Doerrer · Spencer Jolly · House · Melvin · Adamson · Grant · Gao · Bruce, SusMat 3, 721–728, 2023 · 실험만 · DFT 0 · DEM · MPM · FEM 0) — **운전 스택압 문턱의 실험 한 점**: 같은 400 MPa 5 분으로 함께 누른 3 전극 셀 (AM : Li₆PS₅Cl : CNF = 10 : 10 : 1 부피 · 60 °C · 1.4–1.9 V) 을 운전압 0.1 · 0.5 · 1 · 2 · 5 · 50 MPa 로 30 회 — α-Nb₂O₅ (리튬화 +3.8 % · 이방 b +6.6 % [카드 산술]) 는 **≥2 MPa 에서 충전 유지 96 %** · 첫 효율 0.1 MPa 62 % (분모 = 1.4–1.9 V 방전 몫) · LTO (부피 변화 0) 는 **0.1 MPa 에서도 100 %** [인쇄] · 해체 P-FIB 단면은 0.5 MPa 에서 입자 사이 틈 (*"SE/CAM interface delamination"*) · 5 MPa 에서 드묾 (정성 · 공극률 수치 0 · AM 입자 파괴 아님). · 우리 쪽: 단계 5 (복합 가압) → 단계 6 (탈압 · 운전압) 과 같은 꼴의 이력이지만 탈압 경로 · 두께 · 기공 · 순환 중 압력 기록이 없어 **조건 꼬리표 (운전압 후보 0.1 · 2 · 50 MPa) 로만** 쓴다 · 2 MPa 는 우리 SE 항복 척도 (Heckel P_y 138 MPa) 의 ≈1/70 [카드 산술] — 운전압은 틈을 소성으로 메우는 압력이 아니라 탄성 접촉을 붙드는 쪽이라는 읽기는 [추정] · R 축 (접촉 분리) 정성 앵커 · R7 (AM 파괴) 근거 아님 · NCM (충전 수축) 과 부피 변화 부호가 달라 같은 % 로 묶지 않는다 · 입자 크기 교란 (막대 µm Nb₂O₅ ↔ 서브 µm LTO) · 셀 하나. 앞 줄 [Koerver17] (첫 충전 둘레 틈) 와 같은 '접촉 상실' 관측의 압력 축 판이고, 아래 [BenHadjAli26OW] (스택압 9 ↔ 68 MPa 계산) 와 압력 범위가 겹친다.

> 2026-12-18 추가 — `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` [Moradi25] (Moradi · Zahiri · Braun, Nat. Commun. 16, 9266, 2025 · 실험만 · DFT 0 · DEM · MPM · FEM 0) — **낮은 운전 스택압에서 양극 부피 변화의 '부호' 가 Li 금속 계면을 가른다는 실험**: 같은 LCO 를 결 방향으로 충전 축 응력 +/0/− (P ≈+35–38 · Z ≈0 · N ≈−30 ~ −33 kPa [판독] · 60 MPa 고정 틀 · 1.2 mAh/cm²) 로 만들어 Li|LPSC|LIC 셀에서 CCD 지도 (0.2–5 MPa) 를 그리니 N 1.5–7 ↔ P 0.6–7 mA/cm² — 차는 낮은 압력일수록 크고 5 MPa 에서 사라짐 [판독 그림 3d = Source Data] · 양극 몫 = 스택압의 ≈6 % (0.5 MPa) · 1.5 % (2 MPa) [인쇄 p.6] · 음 응력 NMC622 복합으로 1 MPa · 26 °C · ≈5 mAh/cm² 220 회 99 % [인쇄 p.7]. · 우리 쪽: 단계 6 (탈압 · 운전압) 시나리오에 운전압 (0.2 · 1 · 5 MPa) 과 AM 충전 부피 변화 부호 (우리 NMC 입력 = 수축 쪽 · koerver2018 §7-2) 를 짝으로 적는 근거 · 1 MPa 는 Heckel P_y 138 MPa 의 ≈1/140 [카드 산술] — SE 소성 영역 아님 · **kPa 응력은 셀 축 하중 (틀 · 상대극 · 이완 섞임) 이라 DEM 응력 · 입자 ΔV 와 같은 표 금지** · 하중 측정 이완 처리 (400 MPa 20 분 → 60 MPa 72 h 대기 · PEEK 대신 석영 · 평활 없음 [인쇄 p.10–11]) 는 결과 전 대조 항목의 체크리스트로 가져옴 · 공극 · 기공률 수치 0 · Li 음극 계면 (우리 양극 복합층과 다른 계면) · 기전은 저자 가설.

> 2026-12-21 추가 — `lee2026_thioctic_acid_composite_se_porous_carbon_cc_near_ambient_li_metal_assb` [Lee26TA] (Lee · Sung … Y. J. Lee · Moon · S. Park, Nat. Commun. 2026 Article in Press · 실험 + COMSOL 2D 위상장 · 2D 선형 탄성 FEM · XCT 형상 확산 · DFT 0 · DEM · MPM 0) — **근상압 (≤0.3 MPa · 상온) 황화물 Li 금속 셀 · 같은 LPSCl 의 압입 경도가 시편 이력으로 두 배**: 3 µm Li₆PS₅Cl 을 80 °C · 500 MPa · 1 h 열간 가압하면 나노압입 H 2.74 → **5.07 GPa** (5 mN · 최대 깊이 533 nm [SD]) · H/E 0.073 → 0.094 · 제자리 중합 poly(TA) 5 wt% 는 열간 뒤 **1.78 GPa** (냉간 2.61) [인쇄 SI p.23] — 위 `papakyriakou2021` · `mcgrogan2017` 줄의 'Li₆PS₅Cl 경도 0.55–1.87 GPa' 가 이 카드로 **0.55–5.07 GPa (9 배)** 가 된다 [카드 산술 · 남의 줄은 안 고침] · E = H/(H/E) 37.4 (냉간) · 53.6 GPa (열간) [카드 산술 · E 정의 미확인] → MPM σ_y (0.30 GPa) · DEM 항복 캡을 문헌 H 로 고를 때 시편 (냉간 / 열간 · 치밀도) · 하중 · 깊이 칸이 비면 쓰지 않는다 (larson2025 열간 +8 % ↔ 이 논문 +85 % · 하중 100 ↔ 5 mN · 150 ↔ 80 °C). · 우리 쪽 다른 쓸모: ① 단계 6 운전압 꼬리표 — 코인셀 0.3 MPa 는 **웨이브 스프링 식 계산** (잰 값 아님) · 원문 식 (S2)–(S3) 으로 다시 셈하면 0.17 MPa 점은 0.070 MPa [카드 산술] ② 하중 셀 압력 폭 ≠ 부피 변화 — 직렬 스프링 P = K_eff·Δh/A (Li : C = 2 : 1 이면 K_eff 순수 Li 의 2 배 · E 가정 SE 30 · Li 8 · C 300 GPa) 로 다공 탄소 쪽 폭이 두 배인 것을 설명 [인쇄 SI p.38–39] — 우리 그룹 `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` (CNF 층 · 20 MPa · ΔP 2.3 → 1.6 MPa ↓) 와 방향 반대 (처음 압력 · 셀 · 탄소가 달라 판정 안 함) ③ **선형 탄성 Li FEM 의 함정** — 0.3 MPa 외압 2D 모델의 Li|PCM 계면 von Mises 최대 107 MPa (Li 항복 ≈0.8 MPa [masias2019] 의 ≈130 배) · 그림 4e 세로축은 0.5 MPa 에서 잘림 [SD · 카드 산술] → 우리 MPM · FEM 그림에 자름 · 최대값을 적는다 ④ 같은 시료 굴곡도 1.13 (XCT 1.3 µm 형상) ↔ 1.47 (σ 비 × 부피분율) — §J 정의 묶음 (해상도 아래 상을 놓치면 형상 τ 가 작다). · ⛔ 압력 · 응력 값 전이 0 (셀 · 2D 선형 탄성 · '이론 정수압' 207 / 4086 MPa 는 분극 역산 상한 · 4086 은 같은 V_m 으로 재현 안 됨 3782 MPa) · 펠릿 기하 밀도 1.63 g/cm³ (맨 · 열간 · 표 S4 두께) · 원문은 1.64 를 무인용 사용 — 랩 표준과 판정 안 함 · 위상장 · FEM 입력 값 [미확인] · 크리프 식 (S7) 빠짐. · (2026-12-21 전수조사) §I 블록은 두지 않는다 — 이 논문에는 점착 · G_c · W 값이 없고 (경도 · 운전압 꼬리표만) · 같은 저압 Li 금속 묶음의 song2026 (§I-41 · SAICAS) · palmer2026 (§I-42 · 계면 상장) 과 달리 계면 역학 자료가 없어서다.

> 2026-12-21 추가 — `hu2027_stochastic_gamma_random_field_czm_interface_decohesion_nmc811_lpscl_cathode_stress_degradation` [Hu27Stoch] (T. Hu · C.-J. Huang · S. Meng · B. Barua, Adv. Eng. Softw. 224 (2027) 104279 · 2D 연속체 FEM (MOOSE/EEL) + NMC–매트릭스 계면 결합 영역 (bilinear · 혼합 모드 · 비가역) + SE 성질 Gamma 무작위장 (KL) · 실험 Li₀.₅In 반쪽 셀 두 개에 맞춤 · DFT 0 · DEM · MPM 0) — **사이클 계면 박리 모델의 하류 사례 · 입력으로 옮길 값 0**: 18 × 18 µm² · 바깥 경계 전부 고정 (스택압 변수 0 · 실험 압력 값도 없음) · 맞춘 값 둘 (T_n⁰ 2200 MPa · n 6 — 식의 기호와 안 맞음) · 계면 강성 '1 × 10⁷ MPa' (식 (9) 는 Pa m⁻¹ · 단위 어긋남) · 방전 용량 모의 178.2 → 36.7 mAh g⁻¹ (0 → 19 회) ↔ 실험 두 셀 161.9 · 165.7 → 36.4 · 38.5 [벡터 판독] · 같은 데이터로 맞춤 · 검증. · 우리 쪽: ① B1 `liu2023_…` · B2 `moradi2025_…` 의 **압력 축 질문에 답이 없다** (고정 경계) ② 손상을 반응에 거는 꼴의 반례 — η = (1 − D)[[Φ]] − U 는 D ≈ 3 % 에서 과전압 부호가 바뀐다 [카드 산술] → 접촉 원장의 '떨어진 접촉' 은 i₀ · 접촉 면적에서 뺀다 (위 [Taghikhani25] 꼴 (1 − ξ)²) ③ SE 입자 원 쌓기 → 연속 장 넘김에서 **공극 7–12 % [판독] 이 0 이 된다** — 넘김 연산자의 상별 보존표 (단계 0) ④ 경험 공분산의 음의 골 · 첫 0 ≈ r̄ [판독] 을 squared-exponential (ℓ = 2r̄) 이 못 그린다 — DEM 구조로 SE 성질 장을 만들 때의 함정. · 숫자 전이 금지: 2D · 한 실현 · 균질 대조 없음 · NMC '겹치지 않음' ↔ Fig. 9 겹침 · σ^e 뜻 둘 · 매개변수 다수 원문 부재 (원 모델 Hu 2023 JES 170, 123501 요청).

> 2026-12-23 추가 — `merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte` [Merola26TPB] (L. Merola · … · J. Janek, *Joule* 10 (2026) 102444 · 실험 · DEM 0) — **복합체 FIB-SEM 분율 한 점과 '세 물질이 만나는 자리' 라는 관측량**: 단결정 NCM82 (d50 3.3 µm) : LPSCl = 명목 61 : 39 부피 · 한 축 375 MPa 3 분 → NCM 55 · LPSCl 40 · **기공 5 %** [본문 `Table S1`]. ⛔ 맞춤 목표로 쓰지 않는다 — 시료 하나 · 22 × 17 × 15 µm³ [카드 산술] · 압력 뺀 뒤 · 사이클 전후 표기가 엇갈림 · 부피비의 LPSCl 밀도 1.64 는 입력값 (1.86 이면 명목 65.7 : 34.3 [카드 산술]) · 할라이드 복합체 기공 없음. 관측량 제안 (해 볼 수 있는 것): 분리막 전해질 · 양극 전해질 · 활물질 입자가 서로 닿은 세 입자 묶음의 단면적당 수를 거리 문턱을 훑으며 센다 — 분리막 층과 전해질 종류 표지가 있는 침대에서만 가능하고, 원문은 그 양을 재지 않아 견줄 값이 없다.

> 2026-12-21 추가 — `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` [Kong27PF] (D. Kong · X. Hu · H. Hu, *J. Energy Storage* 188 (2027) 126287 · 2D 평면 변형 COMSOL · AT-2 phase-field (l_c = l_i 0.1 µm) + SE 매트릭스 Chaboche 꼴 과응력 점소성 + BV 앞 이진 접촉 표시 a(d) · 180° 박리 3 개 (입력용) · 검증 실험 0 · DFT 0 · DEM · MPM 0) — **충방전 중 계면 · 입자 · SE 손상을 한 d 장으로 푸는 모델의 하류 사례 · 옮길 값 0**: 30 × 30 µm² 양극 단면 (NMC 원 26 개 · 면적 49.27 / 41.00 / 9.73 % [인쇄 p.6]) · **운전 적층압 10 MPa 한 값** · 출발 = 무응력 · 무손상 (*"no prescribed manufacturing residual stress"* p.6) · 첫 사이클 1/2/3C CC-CV · 2.4 V 에서 NMC/SE 계면 길이의 66.6 / 59.2 / 52.1 % 가 갈라지고 접촉 손실이 방전 용량을 8.49 / 11.06 / 11.00 %p 깎는다 [인쇄 p.11 · p.14] · 계면 균열의 57–67 % 가 CV 유지 중 [판독 그림 11] · l_c 0.10 → 0.15 µm 에서 2C 방전 용량 +7.12 %p (접촉 손실 효과와 같은 자릿수 · 부록 A) · SE 점소성은 σ_y0 670 MPa · n 20 이라 10⁻⁵ s⁻¹ 흐름에 σ_vm ≈1.2 GPa 가 필요 ↔ AT-2 인장 강도 ≈0.43 GPa → 사실상 안 흐른다 [카드 산술]. · 우리 쪽: 단계 6 (탈압) 산출물 (잔류 응력장 · 계면 상태 · 초기 결함) 이 이 계열의 빈 입력이라는 두 번째 사례 (첫째 = [Taghikhani25]) · 부록 C 초기 결함 하나 = 용량 −0.85 %p 가 그 민감도의 첫 숫자 · 접촉 원장 결과에 '떨어진 접촉을 반응에서 뺀 판 / 안 뺀 판' 두 줄 (이 논문의 on/off 쌍 계산 꼴). · ⛔ E_SE 29 GPa · σ_y0 670 MPa (경도 ⅓) 를 우리 DEM E_eff 1.35 · MPM E 1.53 · σ_y 0.30 GPa 옆에 같은 물성으로 두지 않는다 · ⛔ 10 MPa 에서 계면 2/3 손실을 [Liu23Vol] 류 '2 MPa 문턱' 과 같은 눈금에 두지 않는다 (깨진 띠가 압축 강성도 잃는 하이브리드 꼴 · 재접촉 없음 · 2D) · ⛔ '건식' = PTFE 섬유화 압연 (Nadernia 의 HEBM 건식과 다른 공정).

> 2026-11-12 추가 — `taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode` (Taghikhani 외, J. Mech. Phys. Solids 198, 106060, 2025 · 2D 평면 변형 유한요소 + AT-1 phase-field 파괴 · COMSOL ≈3.5 M 자유도 · DEM · 소성 없음) — **주어진 미세구조 (NMC811 + Li₆PS₅Cl · 40 × 40 µm² · 공극 "≈15 %" = 손으로 고친 2D 그림의 면적 분율) 위의 충전 중 계면 손상**: 모든 상이 선형 탄성 · 작은 변형 (LPSC E 22.1 GPa · ν 0.37 = DFT 값 · NMC E 175.27 GPa) · 계면 G_c 1.0 J m⁻² · ℓ₀ 100 nm 는 가정값 · **출발 = 무응력** (*"neglects the effect of residual stress developed during the fabrication process … focus of ongoing studies"*, p.9).  0.1 C 충전 끝 용량 [벡터 판독]: 운전 적층압 0 MPa 150.7 ↔ 5 MPa 185.6 ↔ 40 MPa 185.7 mAh g⁻¹ (문턱형 — 저자: *"limitations in evaluating the effects of changing external pressure"*) · 공극 15 % → 0 % 184.1 → ≈190–191 (균열은 공극 없는 쪽이 더 많다) · 계면 G_c 0.2 / 1.0 / 2.0 (무압) 145.6 / 150.7 / 185.8 · 제1 주응력 색 눈금 −200 … 800 MPa.  우리 MPM (J2 · σ_y 0.30 GPa) · DEM 값과 **같은 표에 넣지 않는다** (탄성 상한 · 사이클 고유 변형 ↔ 압밀 · 2D).  가져올 것 = ① 2D 경고 *"The fracture effects are exaggerated in a 2D model because the cracks propagate infinitely in the out-of-plane direction."* (p.12 — 단계 2 · 3 의 2D 벤치마크 한정어) ② 서론은 황화물 SE 를 *"sufficiently malleable"* 이라 하면서 계산은 탄성 — 층③ (형상 소성) 이 하류 사이클 모형에도 비어 있다는 사례 ③ 우리 단계 5 · 6 이 내는 잔류 응력 · 계면 상태가 이 계열 모형의 빠진 입력.  ⚠ 검증 = Bielefeld 2022 재수록 전압 곡선 한 벌 (모형이 +4.7 / +7.0 / +13.7 % 과대 [판독]) · 원문 안 표기 어긋남 16 건 (카드 §3-11) · lei2026 카드 L115 의 "계면 분리 최대 틈 9.3 / 16.0 / 13.8 nm" 는 이 논문에 없다 (다른 Taghikhani 논문일 가능성 · 카드 §0-1).

> 2026-12-27 추가 — `wang2023_phase_field_void_mediated_cracking_li_penetration` [Wang23VoidPF] (W. Wang · J. Wang · C. Lin · H. Ruan, *Adv. Funct. Mater.* 33, 2303484 (2023) · DOI 10.1002/adfm.202303484 · 2D 평면 변형 상장 모형 · COMSOL · 실험 0 · DEM · MPM 0) — **Li 금속 음극 | Li₆PS₅Cl 분리막의 보이드 균열 모형 — 위 줄들의 양극 쪽 방전 · 충전 손상과 같은 그림이 아니다 · 옮길 값 0**: 박리 (방전) 때 전해질은 Li⁺ 가 남아 부풀며 압축이라 금이 없고, 도금 (충전) 때 Li⁺ 가 모자란 자리가 오그라들며 인장이 되어 세 상 (Li · 보이드 · 전해질) 이 만나는 점 근처에서 금이 시작한다.
> · 원문 [p.3–5]: **두 단계를 이어 풀지 않았다** — 박리는 반지름 5 µm, 도금은 10 µm 의 반원 보이드를 새로 심고 시작한다.  기준 문턱 17 (금 없음) – 18 (금 생김) A/m² = 1.7–1.8 mA/cm² (반지름 10 µm · 적층 1 MPa · 인성 입력 K_Ic 0.22 MPa·m^½ · 화학 변형 계수 Ω 22.4 cm³/mol · 20 s 안 · 적층 압력 · 인성 · Ω 는 그 그림에 안 적혀 있어 기준값과 Fig. 8 의 같은 점으로 채움 [카드 해석]) · 인성 입력만 바꾸면 11–12 → 39–40 A/m² [판독 Fig. 8].
> · 왜 못 옮기나 [판독 + 카드 산술]: 40 A/m² (40 mV 를 맞춘 직선으로 바꾼 값 · 실제 전류는 원문에 없음) 로 7 초에 벗길 Li 는 1.9 µm² (폭 50 µm) 인데 그림에서 없어진 Li 는 약 540 µm² 다 (보이드가 커진 208 + Li 윗면이 내려간 335 · ≈290 배) → 초 · 전류는 모형 눈금 · Ω 는 재지 않고 고른 값 (저자: *"currently arbitrary"* SI p.6) · 전해질은 선형 탄성 (입계 · 기공 · 항복 없음).
> · 우리 값과 견준 줄 [판정 안 함]: 옆에서 누르면 금이 안 간다는 지도의 옆 압력 0.47 GPa (Ω 22.4 · 기준 인성 · E 22.1 GPa 로 환산 [판독 Fig. 7]) 는 폰 미제스 0.41 GPa 라 우리 MPM σ_y 0.30 GPa (모형 입력값 · 잰 항복 아님) 를 넘는다 (시연한 3 GPa 는 2.6 GPa) [카드 산술] → 3 GPa 면 LPSCl 은 흐르고, 0.47 GPa (폰 미제스 0.41) 는 실측 압입 경도 0.92 (`ning2023_…` 소결) · 1.62 GPa (`perera2024_…` 조밀) 를 H/3 으로 바꾼 0.31–0.54 GPa 사이라 경계다 [카드 산술 · 카드 해석].  E 22.1 GPa · ν 0.37 (탄성) 을 우리 DEM E_eff 1.35 · MPM E 1.53 GPa · ν 0.49 옆에 같은 물성으로 두지 않는다.
> · 우리 쪽: 견줄 수 있는 것은 순서 (빈 곳이 먼저, 하중 방향이 바뀔 때 금) 와 시작 자리뿐이다 · 가져올 것 = 문턱을 "안 깨진 값 – 깨진 값" 두 점으로 싣는 꼴 · 부피당 문턱 에너지 (J/m³) 는 그것을 낸 길이 (여기서는 K²/(E·ξcr) ≈0.33–0.37 µm [카드 산술 · E 22.1 GPa 로 봄]) 와 짝으로 옮기기 — [Kong27PF] 의 "G_c 는 그것을 낸 E 와 짝으로" 와 같은 규칙.
> · ⛔ "적층 압력을 올리면 더 나쁘다" (5 · 10 MPa) 는 보이드 반지름이 다른 비교 (5 ↔ 기준 10 µm) 이고 그 압력의 문턱 전류를 찾지 않았다 · ⛔ "K_Ic ≈1.1 이면 문턱 없음" 은 계산점 밖이고 원문 직선으로 되셈하면 0.91 (또는 E 를 고쳐 1.6) 이다 [카드 산술] · ⛔ 실측 K_Ic 0.69 (`ning2023_…` 소결 펠릿 · 압입) 를 Ω 22.4 · E 22.1 GPa 그대로 넣으면 이 모형은 적어도 3.9 mA/cm² 까지 금이 안 간다고 답한다 [카드 산술 · 마지막 계산점 기준] (그 펠릿은 3–4 mA/cm² 에서 갈라짐).  DEM 한계 · 전해질 소성 · 탈압: 말 없음.

> 2026-12-27 추가 — `diaz2024_lpscl_in_situ_tem_afm_li_plating_crack_threshold_force` [Diaz24TEM] (M. Diaz · Z. Mohayman · I. Shozib · H. Q. Tu · A. Kushima, *Small Methods* 8, 2301582 (2024) · DOI 10.1002/smtd.202301582 · TEM 안 Li 도금 + AFM 탐침 힘 · 원자 단위 계산 · DEM 0) — **Li₆PS₅Cl 표면의 골에 Li 를 도금하면 골이 갈라지는 것을 직접 봤다 — ⚠ 그러나 이 논문의 nN · MPa · GPa 는 SE 의 강도 · 파괴 입력이 되지 않는다.**
> · 잰 힘은 Li 이 탐침을 미는 힘이다.  깊이 방향 시험은 힘이 0 으로 읽힐 때 (약 4 nN 아래 [카드 해석]) 균열이 이미 147 nm 열렸고, 뒤에 최대 33 nN (탐침과 Li 사이 0.9 MPa · 접촉 넓이는 어림) [본문 p.5 · 판독 Fig. 2H].  옆벽을 민 시험의 "문턱 34 nN" 은 24 nN (변화 없음) 다음 점이고, 저자가 힘 곡선에 그은 두 점선도 ≈33 nN 에서 만난다.  저자는 이 힘이 균열 끝에 굽힘 모멘트를 건다고 보지만, 응력으로 바꿀 자료가 없다 [본문 p.6 · 판독 Fig. 3E · 골 하나].  흠 없는 면은 219 nN 까지, 다른 골은 ≈240 nN 까지 갈라지지 않았다 [SI p.2–4].
> · 340 · 270 MPa 는 잰 응력이 아니라 σ = K_IC/√(πa) 의 셈이고 (K_IC = 파괴 인성 · a = 늘어난 균열 깊이), 넣은 K_IC 0.23 MPa·m^½ 는 LPSCl 이 아니라 **70Li₂S–30P₂S₅ 유리**의 값이다 (`mcgrogan2017_…`).
> · "충방전이 강도를 낮춘다" 는 강도를 잰 결과가 아니라 추론이다: Li 을 빼며 힘이 274 → 248 nN 으로 9 % 주는 동안 골의 폭이 ≈150 nm 더 벌어짐 [판독 Fig. 4A · 시험 하나] + Li 24 개 낱칸에서 하나를 더하거나 빼면 흠 없는 결정의 [100] 인장 세기가 8.74 → 4.00 · 3.54 GPa [계산 · 판독 Fig. 5C].  도금 없이 둔 20 초에는 자라지 않아 저자에게 유리하지만 더 긴 대조는 없고, 줄어든 힘도 문턱 34 nN 의 일곱 배라 느린 균열 성장과 가르지 못한다 [카드 해석].  초록과 본문 p.8 은 단정하고, p.6 과 SI 는 유보한다.
> · 우리 값과 견준 줄 [강도 · 인성은 판정 안 함: 이 논문이 재지 않았고 우리 모델에도 입력이 없다]: 계산 탄성계수 26 GPa (PBE · [100] 로 늘림 · 정의 없음) ↔ 우리 DFT E_VRH 22.06 GPa (다결정 평균) — 같은 크기이고, 방향과 평균이 달라 차이 (18 % [카드 산술]) 에 뜻을 두지 않는다.  우리 DEM E_eff 1.35 · MPM E 1.53 GPa 는 압밀에 맞춘 연화 입력이라 견주지 않는다.  상대밀도 95 % (500 MPa) 는 분모가 없어 우리 기공 10–13 % (300 MPa · 1.64 g/cm³) 와 나란히 두지 않는다.
> · 우리 쪽: SE 파괴를 넣게 되면 후보는 실측 카드다 — `ning2023_…` (소결 · 국부 강도 91 MPa · 외팔보 3 개 · K_IC 0.69 MPa·m^½ · 상대밀도 없음) · `perera2024_…` (99 % 조밀 · K_IC 0.669 · ning 과 같은 연구 묶음) · `song2025_porous_…` (냉간 압축 · K_IC 0.17 = 기공 13 % 펠릿 전체의 값 → 입자 입력이 아니라 검증용).  가져올 것 = 단위 시험 U3 (단단한 구를 눌렀다 떼기) · U4 (판 분리) 에서 판에 걸린 힘과 틈이 처음 생긴 때를 따로 싣는 꼴.  ⛔ "LPSCl 은 0.9 MPa 에서 깨진다" · "강도 감소를 쟀다" 로 옮기지 않는다.  DEM 한계 · 소성 · 제조압을 뺄 때: 말 없음.

> 2026-11-12 추가 — `lu2020_insitu_nanoct_calendering_microstructural_evolution` — 층③ (입자 형상 · 재배열) 의 **LIB 양극 실측 (3D · 누른 채 · 나노 CT 64 nm)**: NMC111 + 탄소-바인더 (90:5:5 · SE 없음) 기둥 (지름 < 90 µm · **옆 구속 없음** · 압력 미기록) 을 22.5 % · 24 % 까지 압축 — 큰 입자 전극 (7.3 ± 3.1 µm) 은 입자 **회전 · 미끄럼 · 불균일하고 약한 (*"heterogeneous and mild"*) 변형** 과 기공 연결 상실, 작은 입자 전극 (5.2 ± 1.8 µm) 은 집단 변형 (ovality 0.65–0.8 에 약 60 % · 방향 군집).  저자의 DEM 한계 문장 (ref 19 = `sangros2019_dem_calendering_lib_electrode`): *"artificially synthesized with spherical particles, ignoring the influence of particle shape and orientation … the carbon-binder domain (CBD) … was not taken into account"* (p.2747) — 구 · CBD 누락 지적이고 접촉 법칙 · 겹침 상한에 대한 말은 없다.  ⚠ 무른 상 = 다공 CBD (눌리면 부피가 준다) ↔ 우리 SE (부피 보존 유동) · 파쇄는 인용 · 추정뿐 · 두 전극은 공급사 · 분포 폭 · 형상이 함께 달라 '입경 효과' 로 못 쓴다 · 역학 계산 없음 (값 전이 없음 — AM 이 얼어 있지 않다는 현상 근거만 · R1).

> 2026-11-12 추가 — `benhadjali2025_cgmd_calendering_to_3d_electrochemistry_assb_cathode` — 'CGMD 구 → 불규칙 모양' 이 **역학이 아니라 기하 후처리** 로 만들어진 사례: 겹침 우선순위 AM → SE → CBD · AM–CBD · AM–SE 겹침의 CBD 부피를 AM / SE 로 옮김 (*"leading to the transformation of the initially spherical particles into more realistic, irregular shapes"* p.3) → INNOV 복셀 메시 → COMSOL 전기화학 (역학 · 응력 · AM 부피 변화 · 외력 없음 · 넘긴 구조 = 목표 두께 그대로 = 되튐 없음 [카드 산술]) · 본문 'plastic' 낱말 0 회 · 모델 쓸 범위 ≤35 % (그 위에서 CBD 부피가 다른 상에 잠식돼 전기전도 감소 · p.2) — 우리 MPM 의 SE 소성 흐름 (형상 변화 = 구성식의 결과) 과 다른 축 · R6 '형상 변형' 의 근거로 인용하지 않는다.

> 2026-11-12 추가 — `benhadjali2026_fully_coupled_chemomech_stress_3d_assb_cathode` [BenHadjAli26FC] (ChemRxiv v1 2026-03-22 · 비심사 · SI 없음 = 물성 표 [미확인]) — 같은 사슬 두 줄 (위 2026-11-06 `benhadjali2026_wip_vs_cup_…` · 바로 위 `benhadjali2025_…`) 이 가리킨 **완전결합 원 논문** (WIP 카드 ref [31] · 같은 FEM 식 꼴): CGMD '20 % 압연' 구조 하나 (기하만 넘김 · 응력 0 출발 · CBD 겹침 부피를 AM / SE 에 더함) → 복셀 메시 → COMSOL 반쪽 셀 · **AM · SE · CBD 선형 탄성** + AM 리튬 고유변형 (Koerver NMC622 ΔV ~4.8 %) + 응력 의존 μ (확산 · E_eq 양방향) · 68 MPa · 측벽 고정 벽 · 분리막 · 집전체 강체 · *"The plasticity as a material property is ignored in this study"* (p.15) — **SE 형상 변화 · 소성 · 접촉 분리 없음** (층③ 선례 아님).
> · 값 (모델 안): 집전체 면 평균 σzz −78 → +35 (충전 끝 · 인장) → −110 MPa · 두께 −0.68 → −3.29 → ≈+0.04 % [인쇄 · 판독] · 다섯 사이클이 같은 꼴로 되풀이되고 사이클 경계에서 되돌아간다 [판독] — 저자의 '첫 사이클 비가역 · 재배열 · 영구 압밀' 해석은 탄성 연속체의 기전이 아니다 [카드 해석] · 국소 '2.5 / 1 GPa' (결론) = 색 막대 끝 (양끝 포화).
> · 우리 쪽: 고유변형 응력은 σ ∝ E — 연화 E (DEM 1.35 · MPM 1.53 GPa) 로는 사이클 응력이 E 비만큼 작게 나온다 (22.06/1.35 = 16.3 배 [카드 산술 · 우리 값]) · 측정 고정 틀 축 응력 변화 (LTO/NCM-811 ≈ −0.05 MPa · InLi/NCM-811 ≈ +1.06 MPa [`koerver2018_…` 판독]) 보다 이 모델 진폭 (≈113 MPa) 이 2–3 자릿수 크다 — 순수 압력 위면 + 미끄럼 벽이면 집전체 면 평균이 인장이 될 수 없으므로 진폭은 구속 방식의 몫 [카드 해석] → 사이클 응력을 낼 때 **경계 (측벽 · 위판 · 분리막) 를 결과 전에 등록** 하고 모델 값이 아니라 측정 축 응력과 견준다.

> 2026-11-12 추가 — `benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode` [BenHadjAli26OW] (Batteries & Supercaps 9 (2026) e202500540 · 위 [BenHadjAli26FC] 의 [26] · [36] = **한 방향판**) — 같은 CGMD '압연 20 %' 구조 (기하만 · 응력 0 출발 · 초기 조건 c = c_min 하나 · 식 13) → 복셀 메시 → COMSOL 반쪽 셀 · AM 안 Fick (응력 항 지움 · 식 4–5) → **NMC811 고유변형 (Koerver ΔV 다시 그림 −7.05 → −0.19 % [판독] · λ 0.024 · Ω ≈1.93 cm³/mol [카드 산술])** → AM · SE · CBD 선형 탄성 · 적층압 **9 ↔ 68 MPa** · C/5–C/20 방전 한 번 · *"the majority of the AM is expected to remain within the elastic regime"* (p.5) · 결론 *"plastic deformation, contact losses, and interfacial debonding"* = 다음 일 (p.12) · 표 1 *"Plasticity: No"* — **SE 형상 변화 · 소성 · 접촉 분리 · 탈압 없음** (층③ 선례 아님 · 불규칙 모양 = CBD 겹침 부피 재배정).
> · ★ **물성 표 (SI 표 S2)**: SE E 18.5 GPa · ν 0.3 — 원전 = **70Li₂S–30P₂S₅ 유리** (`mcgrogan2017_…`) · Li₂S–P₂S₅ 유리 (Sakuda 2013 JCSJ) · ρ 1.87 (출처 없음 · 랩 1.64 와 다른 문헌 값) / NMC811 175 GPa (DFT 원전) · ν 0.3 / CBD 0.35 GPa · ν 0.4 — 가리킨 카드 (WIP ↔ CUP) · [BenHadjAli26FC] 가 같은 값을 썼는지 [미확인].  [카드 산술] SE 구속 탄성률 M = 24.9 GPa ≈ 우리 MPM (E 1.53 · ν 0.49) 의 26.2 GPa · 전단 G 는 7.12 ↔ 0.513 (14 배) — 우리 MPM 은 '부피는 실재 · 전단만 연화' 라 고유변형 체적 응답은 비슷하고 편차 응답이 다르다.
> · 값 (모델 안): 반쪽 셀 0.78 · 1.61 · 2.53 % (9 MPa) ↔ −0.08 · 0.74 · 1.82 % (68 MPa) [인쇄 그림 7a] · 차 0.71–0.87 %p ≈ C-rate 무관 (겉보기 6.8–8.3 GPa · 선형 겹침 꼴) · AM 평균 von Mises 끝 318–463 MPa (68 MPa 가 늘 큼) [판독] · 국소 '3 GPa' (그림 S2 색 막대는 ±300 MPa) · ⚠ 같은 C/20 팽창이 2.52 % ↔ ≈2.25 % 로 인쇄 · µm ÷ % = 43.9–54.9 µm (표 S1 양극 36.8 µm 와 맞는 쌍 없음) → 두께 % 는 기준 길이와 함께만 인용.

> 2026-11-12 추가 — `song2025_insitu_ct_dem_cathode_calendering_nominal_stress_breakage` [Song25CT] — ★ **AM 파괴 판정 축 (조건 R7): 'Song 2025 의 2 GPa' 는 원문에 없다.**  원문 판정 = 입자별 명목 응력 **σm = f_max/d²** (식 3 · p.6 · 그 입자의 최대 접촉력 ÷ 지름²) · 문턱은 숫자로 인쇄되지 않고 Fig 9a 화살표 200 MPa [판독] + 인용 한 문장 (*"NMC particle with a size of 5.5 μm … exceeding 6 mN [38]"* → 198.3 MPa [카드 산술] · [38] = Maeng 2020 나노압입 · 원문 미확인) · 위험 입자 수 분율 0.2 → 1.38 → 20.31 % (압축비 20 · 35 · 50 %) · 평균 입경 6 · 9 · 12 µm → 17.33 · 19.99 · 23.10 % · 분포가 넓으면 16.84 % (탄성 구 + 평행 결합 DEM · E_NCM 47 GPa · 입자는 깨지지 않는다 = 사후 표지 · 깨진 입자와의 수 대조 없음).
> · [He26Cal] 이 "[38] Song 2025 에서 차용" 이라 적은 **Z 축 응력 > 2 GPa** 는 이 논문의 본문 · SI 어디에도 없다 (값 10 배 · 정의도 다름) — he2026 원문 재확인 대상.  두 DEM 은 응력 수준이 한 자릿수 다르고 (he2026 평균 입자 힘 ≈20 mN @ 3.6 µm = 이 논문 정의로 1.5 GPa ↔ 이 논문 평균 σm 0.15 GPa @ 압축비 50 %) 둘 다 문턱이 '그 모델의 평균 입자가 막 걸리는 자리' 에 있다 → **문턱 숫자만 옮겨 쓸 수 없다.**
> · 실측 · 우리 식과의 자리: 같은 꼴의 낱알 압괴 강도 σ_F = P_f/D² ([Wheat23] 평판 207 ± 49 · 원뿔 팁 67 ± 21 MPa) 의 평판 값과 같은 크기 · 우리 Auerbach 사다리로는 이 논문 문턱 힘 = 9.1 P_c (5.5 µm) · 16.5–19.7 P_c (우리 AM_P 10–12 µm) — 우리 '파편화' 11·P_c 선 (133 · 110 MPa) 이 더 낮다 (두 선이 만나는 지름 ≈6.7 µm) [카드 산술].  이 논문은 강도를 크기 무관 상수로 두므로 *"큰 입자가 더 잘 깨진다"* 는 접촉력 분포의 결과이지 강도의 크기 의존이 아니다 ([Zhang26XCT] 줄이 요구한 '크기 정규화 판정' 을 압연 DEM 에서 실제로 쓴 예).
> · 층③ (형상 · 재배열) 쪽: 누른 채 CT 에서 AM 은 위층 (압자 쪽) 부터 눌리고 (이웃 거리 판 쪽 −15.61 % ↔ 박 쪽 −10.35 % · 압축비 0 → 24 %) 압축비 ≈38–43 % 부터 *"extensive particle fragmentation"* — DEM 은 그 구간을 겹침 (압축비 50 % 에서 구 부피의 17 % [카드 산술]) 으로만 지난다.  저자가 든 실험 ↔ 계산 차이의 원인 = *"the plastic deformation and breakage of the particles"* (p.4).

> 2026-11-12 추가 — `hiramatsu1966_tensile_strength_irregular_piece_sphere_point_load` [HiraOka66] — ★ **AM 파괴 판정 축 (조건 R7) 의 강도 규약 원전**: 원문 식 (13) = **S_t ≑ 1·4 F₀/(2πa²) 또는 ≑ 0·9 F₀/d²** (F₀ = 깨지는 하중 · d = 두 하중점 거리 · Int. J. Rock Mech. Min. Sci. 3, 89–99, 1966 · p.97) — 첫 꼴 = 2.8 F₀/(πd²) = 0.891 F₀/d² (`stallard2022_…` 식 4 · `dang2019_…` 식 [1] 과 같은 꼴) · 둘째 꼴 0.9 = 그 반올림 · **계수 1 (`wheatcroft2023_…` σ_F = P_f/D² · `song2025_insitu_ct_dem_…` σm = f_max/d² · 우리 `fracture_classify_strength` σ_nom = F/(2R)²) 은 원문 꼴이 아니다** (0.9 의 1.111 배 · 2.8/π 의 1.122 배 [카드 산술]).  계수의 뿌리 = **탄성 구** (반지름 a) 의 두 극 모자 (반각 θ₀) 에 고른 수직 압력을 준 Legendre 급수 해 → 하중 축 중심의 원주 인장 1·21–1·36 F/(2πa²) (θ₀ < 5° · Poisson 수 m 3∼7) + '최대 10 %' → 1·4.  불규칙 시편은 3D 동결 광탄성으로 넓힌 적용 범위이고, 8 암석의 원판 지름 압축 (Brazilian) 강도와 Fig. 7 로 대조 (평균 표지 비 0.92–1.01 · 단일 49 점 중앙 1.07 · 10–90 % 0.71–1.60 [판독]).
> · [카드 산술] 원문 식 (11) · (12b) 의 중심 닫힌 꼴 **σθ(0) = 21/(14 + 10ν) · F/(2πa²) = 42/[π(14 + 10ν)] · F/d²** (θ₀ → 0 · E 무관) — ν 1/3 · 1/7 → 1.2115 · 1.3611 (원문 범위를 정확히) · ν 0.3 → **0.786 F/d²** = [Wheat23] 탄성 FE 중심 ≈0.79 [판독] 와 같다.  그러나 원문 Fig. 5 의 축 분포 · '최대 10 %' 는 급수를 **네 항 (n ≤ 3) 에서 자른** 계산과 맞고, 수렴 해는 하중점 쪽으로 인장이 커진다 (ν 0.3 · θ₀ 10 → 3° 에서 축 최대 0.84 → 3.18 F/d² — [Wheat23] FE 평판 1.38 · 원뿔 4.77 과 같은 꼴) → 1·4 는 수렴 해로 보면 **중심 쪽 값의 규약**이다 (원문 계산 항 수 [미확인]).
> · 우리 쪽 쓰임: ① 문헌 강도는 **c (1 · 2.8/π · 0.9) 와 함께** 적고 DEM 에서는 **하중 공간** (P_f = σ_F·D²/c) 으로 견준다 — [Stallard22] 185.6 · [Dang19] 188 MPa (c 2.8/π) 는 우리 c 1 분류기에 각각 208.2 · 210.9 MPa ② 진응력이 필요하면 중심 0.786 F/d² (ν 0.3) · 0.810 (ν 0.25) — "입자 인장강도" 를 진응력 하나로 옮기지 않는다 (축 최대가 θ₀ 10–3° 에서 중심의 1.1–4 배) ③ 우리 AM–AM 접촉의 Hertz 반각 ≈7.5° (F/D² 109 MPa) · 9.3° (207 MPa) [카드 산술 · E\* 74.67 GPa] 은 원문 분석 범위 (θ₀ < 5°) 밖 ④ 2D 짝 (불규칙 판 · 선하중 S_t = 2F₀/(πdt) · p.98) ↔ 3D (0.9 F₀/d²) 는 같은 F · d 에서 1.41 배 — 2D 쪼개짐 문턱을 3D 로 옮기지 않는다.  ⚠ 재료 = 암석 cm 시편 · 정적 (하중 속도 [미확인]) — NCM · LPSCl 값 0 · 다접촉 · SE 에 싸인 조건 · 크기 효과 · 입계 파괴 없음.  2 차 인용과 다른 점 (그 카드 · 이 문서의 다른 줄은 고치지 않았다): 쪽 = 89–99 (89–90 아님) · 머리글 학술지 = "Int. J. Rock Mech. Min. Sci." · 인자 = 탄성 구 해석에서 나왔다 (불규칙 조각용 경험 인자가 아니다 — G 절 [Stallard22] (b) 줄의 "불규칙 조각용" 포함).

> 2026-11-12 추가 — `morrissey2013_eepa_elastoplastic_adhesion_dem_iron_ore_fines_thesis` [Morr13] — **EEPA 의 원전: '탄소성' = 접촉 법칙의 강성비 이력 · 입자 형상은 그대로**: 처녀 재하 f₀ + k₁δⁿ · 제하/재하 f₀ + k₂(δⁿ − δpⁿ) (k₂ 는 하중과 무관한 상수) · 끌어당김 f₀ − k_adhδ^X (식 4.1) · δp = (1 − k₁/k₂)^(1/n) δ (식 4.19) · f_min = (3/2)πΔγa (a = 소성 접촉 반지름 · 식 4.11–4.12) · k_adh = f_min/δ_min^X 를 유도 (식 4.16) · n = 1 (선형) / 1.5 (비선형 · k₁ = (4/3)√R\*E\* · 6–8 장 전부) — *"For simplification purposes, the EEPA model omits the yield point"* (p.77) = 경도 캡 없음 → Thornton–Ning · Tomas 와 다른 층 · 우리 `hooke/hysteresis` 와 같은 층.
> · DEM 한계 (원문): *"The particles are rigid but are subject to local deformation in places of contact"* (p.37) · 겹침 *"typically less than 1% of the particle diameter"* (p.39) · 흔한 접촉 모델은 돌기 · 거칠기를 고려하지 않음 (p.62) · 소성 접촉 모델은 *"difficult to establish the model parameters"* (p.48) → 우회 = 입자 하나를 응집체 (meso) 대리로 두고 벌크 시험 (EPT · K0 · Jenike) 으로 보정 (p.64).
> · 탄성 접착 (JKR) 은 응력 이력이 없다: 100 · 200 · 500 kPa 압밀 뒤 무구속 강도 ≈ 1.23 · 1.23 · 1.33 kPa (p.60–61) · 판을 뺀 뒤 정점 변형률의 49–55 % 가 돌아옴 [판독-벡터] ↔ 보정된 EEPA (7 장) 는 3.6–4.6 % · 압밀 응력에 따라 자라는 유동 함수 (조건 다름 — JKR 시험의 강성 · 크기 미인쇄).
> · 2D ↔ 3D: 한 겹 평면 (6000 구) 에서만 공액 전단띠가 또렷 · *"just a few particles thick"* 이어도 팽창이 3D 상호작용으로 사라진다 (p.209) · 3D 원통은 전단 영역이 없거나 못 찾을 수 있다 (p.212) — 거친 평균 단면으로 확인.
> · ⚠ 원문 인쇄 어긋남 (그 카드 §3-9): 식 (4.1) · (4.17) · (4.29) 셋째 가지에 δ 빠짐 · 식 (4.13) γ ↔ 본문 λ · 흐름도 그림 4.6 의 판정 기호가 식 (4.1) 과 반대 · 식 (6.1) C_p = δp/δ 는 n = 1 에서만 정확.

> 2026-11-12 추가 — `cottrino2013_insitu_xct_granulated_alumina_die_compaction` [Cottrino13] — 층③ (입자 형상 · 재배열 · 파쇄) 의 **세라믹 과립 실측 (3D · 금형 안 · 꺼내지 않음 · ≤ 113 MPa · 전지 재료 아님)**: '입자' 가 다공성 응집체일 때의 순서 = 재배열 → 과립 파쇄 (바인더 없음 · 유리 상태 바인더 = 취성) 또는 과립 변형 (습해서 Tg 가 40 → −19 °C 로 내려간 바인더 = 소성) → 속 빈 과립의 가운데 공동만 잔류 (110 MPa 에 가장 큰 결함 열 개 평균 54–86 µm = 과립 하나 크기 · Table 3).
> · ★ **조건 R3 (입자 경계 기억) 쪽**: 과립 윤곽은 8 MPa 에 전부 · 18 MPa 에 아직 상당 부분 보이고 60 MPa 부터는 이 해상도 (복셀 2.5 µm · 과립 지름당 20–36 복셀) 에서 사실상 안 보인다 [판독 · 육안 · Fig 7] — 그러나 저자 스스로 2 µm 아래 기공이 높은 압력에도 남는다고 적었고 (p.122) 높이 ↔ 보이는 기공 대조로는 110 MPa 까지 과립 바탕의 순 치밀화가 0 ± 2 % [카드 산술] → **영상에서 경계가 사라지는 압력은 해상도가 정한다** (경계가 없어졌다는 증거 아님).  바인더 있는 건조 과립에서는 저자가 같은 공동 무리를 8 → 18 → 60 → 110 MPa 네 단계 내내 점선 원으로 따라간다 (이웃 관계 유지 · Fig 7b).
> · ★ **거시 곡선의 꺾임 ≠ 기전의 경계**: 압밀 곡선에서 읽은 과립 항복 압력 Py 1.5–5 MPa (Table 2 · 곡선 미게재) 의 1.6–5.3 배인 8 MPa 에서 *"granules have only began to deform or fracture"* (p.117) · 습한 바인더 과립은 Py 뒤 (7–19 MPa) 에도 자리를 바꿔 같은 과립을 따라갈 수 없다 (p.119) — 재배열이 단계 I 에만 있다는 통념과 반대.  ⚠ 한 종류 과립 · 배치마다 시료 하나 · Py 근처 (< 7 MPa) 영상 없음 · 17–19 MPa 의 파쇄는 *"difficult to observe due to insufficient resolution"* · 힘–변위 · 상대밀도 없음 → 우리 쪽에는 값이 아니라 **방법** (같은 시료를 단계마다 찍어 표지를 추적 · 추적이 끊기는 구간 = 재배치) 과 **경고** (Heckel 단계 경계 · '판 응력이 처음 오르는 충전율' 을 기전의 경계로 읽지 않는다 — 구조 관측량으로 따로 받친다) 만 온다.  우리 재료 쪽 같은 부류의 실측 = `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` (LPSCl 큰 2 차 입자 파쇄).

> 2026-11-12 추가 — `yano2024_eepa_binary_mixture_plasticity_compression_dem` [Yano24] — **EEPA '소성' = 접촉 강성비 (λp = 1 − k₁/k₂) · 모양 불변** 을 같은 그룹이 이원 혼합에 쓴 예 · ★ **이종 접촉 규칙 (처음 제안 · p.147 *"独自に定義"*)**: λp* = 1 − E₁*/E₂* 에 식 (7) 의 두 입자 환산 영률을 넣는다 → E₂ · ν 가 같으면 (1 − λp) 의 조화평균 → NCM (0.38) – Li₃PS₄ (0.70) = **0.60** (yano2026 의 NCM–LPSCl 0.619 는 이 규칙의 값이지만 이 논문에는 없다 — 같은 규칙에 yano2026 표 2 입력이면 0.601, NCM E ≈ 134–141 GPa 여야 0.619 [카드 산술]) · 0.38 · 0.60 · 0.70 을 바꿔도 S-S 차가 조성 효과보다 훨씬 작아 실험이 규칙을 가려내지 못했다 (초록의 *"validated"* 는 과장).
> · DEM 한계 (원문): *"soft sphere model を適用した。そのため，塑性モデルを導入したとしても配位数や接触面積は実験と定量的に一致するわけではない"* (p.148) · 형상 · 균열 · 입도 분포 무시 (p.148 · p.150) · EEPA 상수 점착은 JKR 과 *"原理的にまったく同じ付着現象を再現することはできない"* (p.146) · E 절반 = 계산 부하 (p.146).
> · 접촉 면적 (겹침 교차원 πR_a²) 의 접촉당 평균은 조성과 무관하게 종류가 정한다 (탄성–탄성 69–75 · 탄성–소성 114–123 · 소성–소성 149–155 µm² · 대표 δ/D 1.8–4.0 % [카드 산술]) — 기하 (Hertz 꼴) 면적이지 Tabor · 소성 면적이 아니다.
> · ⚠ 원문 어긋남 (그 카드 §3f): 잔류 변형률 기울기 귀속이 그림 7 과 뒤바뀜 (본문 실험 −0.0824 · 수치 −0.0591 ↔ 그림 7 최소제곱: 수치 −0.0823 · 실험 −0.0590 [벡터 판독]) · 결론의 'Vp 0.25 소성–소성 우세' 는 본문 (탄성–탄성 54.9 %) 과 반대 · 실험 25 kN · Ø 11.3 mm (249 MPa) ↔ 그림 6 ≈ 291 MPa.

> 2026-11-12 추가 — `yano2023_eepa_bimodal_size_plasticity_compression_dem` [Yano23] — 같은 그룹이 같은 EEPA 를 **크기 이원** (50 / 12.5 µm · 같은 재료) 에 쓴 앞 논문 · DEM 한계 원문: *"In the EEPA model, the plastic deformation of the particles is expressed as an overlap between particles while maintaining their shape, whereas the cohesive force is considered a constant pull-off force."* (p.3) · *"Particle deformation was expressed as particle overlap, whereas the particle shape remained spherical."* · *"the contact area calculated using this method would be underestimated as the contact area increases, owing to particle deformation in the real particles."* (p.5) · 소성 매개변수 연구가 모자란 이유 = 앞 연구가 실제 분말의 사례 연구 (*"the parametric discussion of particle plasticity still needs to be solved"*, p.2) · 우회 = λp (k₂/k₁) · 비용 = E 절반 · GPU · ≤ 10 만 입자 · 맞춘 값 0.
> · ★ **크기별 점착 f₀ = −(8/3)πγR\*** (SI 식 S4 · JKR 의 0 겹침 힘 · γ 0.1 J/m²) → 큰–큰 · 큰–작은 · 작은–작은 −1.05 × 10⁻⁵ · −4.19 × 10⁻⁶ · −2.62 × 10⁻⁶ N (표 2 · R\* 12.5 · 5 · 3.125 µm) = `yano2026_se_psd_width_ionic_tortuosity_dem` 표 3 의 세 f₀ 와 같은 수 (그 카드 L153 의 '1.5πγR\* 로 읽으면 R\* 22.2 · 8.9 · 5.6 µm' 는 이 논문 식 (8) f_min 의 꼴 — 카드 문제 · 고치지 않음).
> · 종류별 접촉 (그림 9–11 · 뺀 뒤로 추정): 접촉 **수** 몫은 Vf 가 · **면적** 은 λp 가 정한다 · 소성에서 큰–큰 접촉당 면적이 작은 입자 ↑ 에 준다 (λp 0.7: 143 → 96 → 56 µm² [카드 산술]) · 원문 정성 문장 *"The fine particles located in the interstitial voids of the coarse particles are not subjected to compressive forces because of the force chain formed by the coarse particles."* (p.8) — 하중 몫 값 없음 · 두 크기가 같은 재료라 우리 AM (단단) / SE (무름) 하중 분담 (조건 R1) 과 다른 계.
> · ⚠ 원문 어긋남 (그 카드 §3g): 그림 10 · 11 캡션 (패널 수 · λp) · 공극 정의 문장 · 'λp 0–0.5 = 단단한 재료는 Vf 0.3 최저' (p.9) ↔ 그림 7 의 λp 0.5 · '400 MPa 로 유지' ↔ 그림 S7 (위치 유지 · 힘 완화) · 표 S2 ↔ 그림 S5.

> 2026-11-12 추가 — `hayashi2025_wip_temperature_void_xct_wet_process_ncm111_lpscl_cathode` [Hayashi25] — 층③ (입자 형상 · 재배열) 의 **복합 양극 실측 사진 (cryo-FIB 단면 SEM · 정성 · 한 시야씩 · 등방 600 MPa)**: 상온 가압 뒤에도 *"most AM and SE particles remained isolated, with boundaries"* · 190 °C 에서야 *"the SE particles coalesced to form large particles without boundaries"* (p.5) → **조건 R3 (SE 입자 경계 기억)**: 상온 가압체에는 SE–SE 경계가 남는다 (우리 복셀 FV 의 SE–SE 계면 저항 0 = CONTACT_FREE 가지가 상한 쪽이라는 표기 · Rint ② 의 계면 항과 같은 방향 · 정량 없음).
> · ★ **"두 단계" (p.5 · Fig. 8)**: 두께는 1 s 에 끝나고 (≈170 → 95 µm) 보이는 기공은 60 s 까지 뒤따라 준다 (0.087 → 0.029 @100 °C) — 저자: *"densification was interrupted due to contact with each AM particle"* · *"the contact of the AM particles resulted in releasing applied pressure in the surroundings"* = AM 골격의 하중 가림 (조건 R1 · 우리 DEM 의 AM-shielding · MPM 'AM 하중분담 ②' 진단의 실험 쪽 말 — **추론이고 응력 측정이 아니다**).  ⚠ 둘째 단계는 시간 의존 유동이라 우리 DEM (탄성-이력) · MPM (속도 무관 J2) 에 없는 축이고, 두께가 같이 줄지 않아 (94.5 · 99.0 · 97.5 µm) 전체 기공의 감소인지 큰 기공이 해상도 아래로 나뉜 것인지 원문이 가르지 못한다 — 재현 표적으로 삼지 않는다.

> 2026-11-12 추가 — `kawaguchi2018_dry_coating_model_se_particle_powtec` — **(1) 구 DEM 이 못 그리는 것의 실험 진술 (기전 원전 · 제안 수준)**: *"plastic deformation and coalescence of guest particles occurred without breakage and attrition of host particles"* (p.585 · Fig. 7 (a) 초기 → (b) 게스트 소성 변형 · 합체 → (c) 연속 코팅 층) — 서브 µm 게스트 (부피 D50 0.95 µm) 낱알이 ≈0.5 µm 연속 막 (한 입자 단면 · Fig. 6) 이 되어 낱알 경계가 사라진다 · 저자가 든 이유 = 두 재료의 역학 성질 차 (*soft and ductile* ↔ *rigid and brittle*).  근거 = 한 조건 (16,000 rpm · 5 min · 70 : 30 wt%) 의 처리 전후 SEM/EDX — 시간 순서 시료 · 변형량 측정 없음.  ⛔ 명목상 같은 조건을 다음 논문 (위 10-13 줄의 `kawaguchi2017_…`) 은 '불연속 코팅' 으로 분류한다.
> · **(2) 황화물 SE 의 압입 값 (모델 물질 선정 근거 · SI)**: 압분 펠릿 · Berkovich · 변위 0.03 mm/min · P_max ≈20 N · 깊이 ≈70 µm [판독 Fig. S1] — 상대 잔류 깊이 **0.80** (75Li₂S·25P₂S₅) ↔ **0.94** (Na₂SO₄) = 탄성 회복 몫 20 % ↔ 6 % [카드 산술] · 하중 구간 기울기 (√P–h) 6.06 ↔ 6.79 ×10⁻² N^0.5/µm [SI Table S1].  **경도 · 영률 · 항복 · 크리프 · 펠릿 밀도 · 성형 압력 · 반복 수는 없다.**
> · 규모 주의: 압흔 한 변 ≈0.5 mm [카드 산술 — 이상 Berkovich] = 입자가 아니라 **압분체** 의 응답.  이상 면적 (24.5·h²) 을 가정한 겉보기 접촉압 0.17–0.27 GPa [카드 산술 · 원문에 없음 · 대조값으로 등록하지 않는다] ↔ 정본 나노압입 경도 (mN · 깊이 0.2–2 µm · 각 카드 값): `mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation` 1.9 · `papakyriakou2021_mechanical_behavior_inorganic_li_solid_electrolytes_nanoindentation` 1.87 · `lee2025_heckel_argyrodite_powder_densification_nanoindentation` 1.41 · `var2026_sulfide_se_mechanical_properties_local_indentation_pellet` 0.55–0.87 GPa — 한 표에 섞지 않는다 (우리 Heckel P_y 138 MPa = 균질화 규모 ↔ MPM σ_y 0.30 GPa = 입자 규모).
> · 단위 시험 U3 (단단한 압자를 눌렀다 떼기) 의 보고 꼴 후보: √P–h 곡선 · 하중 기울기 · 상대 잔류 깊이.

> 2026-12-27 추가 — `kim2024_lgps_particle_size_pellet_indentation_elastic_recovery_hardness` [Kim24LGPS] (H. Kim · K. Hikima · K. Watanabe · N. Matsui · K. Suzuki · S. Obokata · H. Muto · A. Matsuda · R. Kanno · M. Hirayama, *Mater. Trans.* 65, 861–866 (2024) · DOI 10.2320/matertrans.MT-Y2024001 · 실험 · 계산 없음) — **되풀이 압입의 탄성 회복은 압력을 뺄 때의 펠릿 되돌아옴 (springback) 과 같은 표에 놓지 않는다.**  550 MPa 로 누르고 뺀 **LGPS** 펠릿 (LPSCl 아님 · 1.63 g/cm³ · 상대 77.6 % · 되셈한 분모 2.10 · 유지 시간 미기재) 의 표면 한 점을 눌렀다 뗀 깊이이고, 펠릿 두께 · 누른 채 밀도는 없다.
> · 원문 [본문 Table 2 · 3 · 시료 수 · 오차 · 시험기 눌림 보정 없음]: 손으로 간 가루 (d50 1.32 µm · 아래 '굵은 쪽') ↔ 헵테인 볼밀 가루 (0.46 µm · '가는 쪽') — 피라미드 10 N 의 Meyer 경도 0.41 ↔ 0.51 GPa · 상대 잔류 깊이 (남은 깊이 ÷ 최대 깊이) 0.75 ↔ 0.71 · 구 (⌀1.2 mm · 20 N · 50 회) 의 탄성계수 21.7 ↔ 15.0 GPa (푸아송비를 나누지 않은 값).  밀도는 두 입경이 같다.  기공 22 % 압분체의 응답이라 입자 경도가 아니다.
> · 다시 읽으면 [판독 ±0.1 µm · 카드 산술]: **되돌아온 깊이는 두 압자 모두에서 가를 수 없다** (구 50 회차 8.7 ↔ 8.5 µm · 회차 사이 흩어짐 1 µm 안팎 · 피라미드 한 번씩 8.3 ↔ 8.4 µm) → 잔류 깊이 비의 차는 회복이 아니라 파인 깊이 (25.0 ↔ 20.8 µm) 의 차다.  경도의 순서는 셈법을 바꿔도 남지만 (1.24–1.35 배), 탄성계수의 순서는 셈법에 달려 있다: 저자처럼 절편을 준 직선의 기울기면 가는 쪽이 낮고 (50 회차 · 2 N 위 · 부하 20.7 ↔ 13.6 · 제하 26.5 ↔ 21.7 GPa), 원점을 지나는 직선 (23.6 ↔ 26.2) · 20 N 한 점 (23.9 ↔ 24.7 GPa) 에서는 가는 쪽이 낮지 않다 (0.99–1.11 배) → 어느 쪽이 낮은지 정하지 않는다 (첫 회의 깊은 자국이 진짜라면 가는 쪽이 정말 낮을 수 있다 · 압흔 모양 자료 없음).  첫 회에 가는 쪽이 11 µm 더 들어간 것 (하중이 0 을 떠난 깊이부터) 도 80 % 가 2 N 아래라 입자 흐름인지 겉층 · 자리 잡기인지 못 가른다 (2 N 위에서도 1.3 배 더 들어간다).
> · 우리 값과 견준 줄 [카드 산술 · Hertz · 판정 안 함]: 같은 구를 20 N 으로 누르면 탄성 깊이가 우리 MPM (E 1.53 GPa · ν 0.49) 45 µm · DEM 연화 (E 1.35 · ν 0.3) 55 µm ↔ 이 LGPS 실측 ≈8.6 µm · LPSCl 조밀 E 24 GPa 로 셈하면 8.1 µm → 소성도 입자 사이 빈틈도 없는 매끈한 덩어리의 탄성 셈으로는 연화 영률이 접촉 회복을 5–6 배로 키우는 방향이다 (실측은 자국이 난 기공 22 % 펠릿 · 자릿수만 읽는다 · DEM 은 이력 비가 회복을 따로 정한다).  단계 6 에 연화하지 않은 탄성 갈래를 하나 둘 까닭이 된다.  경도 ÷ 3 = 0.14 · 0.17 GPa 는 원문에 없는 환산이고 기공 22 % LGPS 의 값이라 MPM σ_y 0.30 · Heckel P_y 0.138 GPa 의 근거로 쓰지 않는다.
> · 쓸 것 (U3): 되풀이로 다진 뒤 재기 · 되돌아온 **몫과 깊이**를 함께 보고 · 깊이 0 점 · 절편 여부 · 맞춤 가지 · 하중 구간을 결과 전에 적기.  ⛔ "입경을 줄이면 springback 이 커진다 / 황화물에서 Hall–Petch 를 확인했다" 로 인용하지 않는다 — 입자 크기 두 점이고 결정립을 재지 않았으며 본문의 말도 *"suggests"* 다 (결론은 *"can be attributed to"*).  In–Li 셀의 균열 억제는 원문 참고 9 의 결과다.  DEM 한계 · 소성 계산의 말 없음.

> 2026-11-12 추가 — `kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` [Kalnaus23] (Kalnaus · Dudney · Westover · Herbert · Hackney, *Science* 381, eabg5998, 2023 · 총설 · 자체 실험 · 계산 0 · **숫자는 전부 2 차 인용**) — SE 가 응력을 푸는 길의 **분류 지도** (Fig. 3): 비정질 · 유리 = 국소 **치밀화** + **등적 전단** · 결정 세라믹 = (미리 넣은) **전위 인성** · 셋 다 안 켜지면 **균열** — *"When the inelastic flow cannot be activated at a specific length and time scale, the stress relief proceeds through fracture."* (p.2/8).  ⛔ 범위 = 운전 (사이클) 중 응력 · **Li₆PS₅Cl · 분말 압밀 · 성형압 · DEM · FEM 은 0 회** → 절대값 전이 0 건 · 아래는 한정어 · 구조 문장으로만.
> · **결정 세라믹**: *"ceramic electrolytes do not activate slip systems at room temperature but instead fracture"* (p.4/8 · 산화물 문맥 · LLZO · TiO₂ 예) · **비정질** (조성 계열 *"oxides, sulfides, and a variety of mixed compositions"*): *"At macroscale, these materials are brittle, yet locally densification and shear flow may allow stress reduction without fracture"* · 좌우하는 물성 = **E/H 와 푸아송비** (p.4/8).  우리 MPM (J2 · 등적 · 속도 무관 · 파괴 없음) 은 이 지도의 **Shear 칸 하나**다 — 재료 수준 부피 감소 (치밀화) · 균열 칸이 없고 DEM 도 SE 파괴가 없다.  ⇒ 우리가 맞춘 σ_y (단계 4) 는 '전위 소성의 항복' 이 아니라 **압밀을 내는 기전 전부의 대리** 라고 적는다 [카드 해석 · 황화물 argyrodite 를 시험한 문장은 아니다].
> · **시간 의존 · 탈압 (단계 6 · U3)**: 황화물 유리 (Li₂S–P₂S₅) 의 상온 나노압입에서 *"both creep and relaxation within one load-unload cycle"* — 이완 = 점탄성 변형의 되돌아옴 (p.5/8 · ref 70 Athanasiou 2022 · **값 · 조성 · 하중 미기재**) · *"stress-induced densification in glass can be partially recoverable, unlike permanent plastic shear flow"* · Lipon 반복 압입 (Fig. 4 · ref 64 재게재) [판독 · 벡터 경로]: 봉우리 유지 ≈10 s 에 깊이 **+4.9–6.9 nm** (깊이의 6.3 → 2.4 %) · 절반 하중으로 뺀 뒤 ≈10 s 동안 즉시 변화의 **0.27–0.30 배** 를 더 되돌아온다.  속도 무관 모델은 유지 중 · 제하 뒤 변화 0 을 낸다 → 탈압 결과에 **잰 시점** 을 적고 "유지 구간의 변화는 모델 범위 밖" 이라고 미리 등록한다.  재료 = Lipon 박막 · 황화물 **유리** (Li₆PS₅Cl 크리프의 크기는 `papakyriakou2021_…` 가 유일).
> · **E/H 잣대에 우리 모델 재료를 대 보면** [우리 산술 · 판정 아님]: Lipon ≈23 · 산화물 유리 10–13 (총설 p.4/8) · 70Li₂S–30P₂S₅ 유리 9.7 (`mcgrogan2017_…`) · Li₆PS₅Cl 18–20 (`lee2025_heckel_…` E 27.6 / H 1.41 · `papakyriakou2021_…` E_r 33.8 / H 1.87 — 압자 · 하중 · 시편이 달라 순위 아님) → Tabor 꼴 H/(3E) = **1.4–3.4 %** ↔ 우리 MPM 연화 재료 (E 1.53 · σ_y 0.30 → 일축 0.318 GPa) 의 항복 변형률 **≈21 %** — 연화 영률은 항복까지 쌓이는 탄성 변형을 한 자릿수 키운다 (탈압 되돌아옴의 탄성 몫을 읽을 때 같이 적을 한정어 · 연화값은 물성이 아니라 재배열의 대리 — frame [2]).
> · ⚠ 쓰지 않을 문장: "Li₆PS₅Cl 은 소성 · 크리프한다 (Kalnaus 2023)" (argyrodite 0 회) · "황화물 K 0.2 (Kalnaus 2023)" 를 독립 근거로 (원전 = `mcgrogan2017_…` 의 **풀린 70 : 30 유리 · Vickers** 0.23 — 총설이 재료 · 방법을 뗐다).

> 2026-11-12 추가 — `choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition` — Shi 2019 의 *"plastic deformation of LPS particles, which has been observed experimentally.[29]"* 의 **원전 확인: [29] 의 문장은 관찰이 아니라 해석이다.**  기공 원천 분해 (PDP · S_Pore,i = (k·S_i) ∩ S_Pore · k [미확인]) 가 기공 부피의 59.10 % 를 NCM · 40.90 % 를 SE 에 돌렸고 (Table 3), 이를 *"the solid electrolyte with a low bulk modulus (B_Li₃PS₄ ≈20 GPa) has excellent plastic deformation characteristics, and the cathode active material with poor deformability (B_NCM ≈140 GPa) is hard and induces more pore structure"* (p.23744) 로 설명 — 변형 측정 · 입자 전후 영상 · 압력 계열 없음 · SE = **LPN821** ((Li₂S)₈(P₂S₅)₂(Ni₃S₂)₁ · LPS 유리 아님) · 압력 = 231 MPa 적층 한 조건 (뒤에 사이클 1 회) · 정성 관찰은 *"in close contact"* 한 문장 · 입경 (SE 6 > AM 4 µm) · 부피 차도 같이 걸린 비교.
> · ⚠ 체적 탄성률은 소성의 척도가 아니다 — 우리 MPM 은 거꾸로 SE 체적 강성을 실제값 (K 25.5 GPa · ν 0.49) 으로 두고 전단만 무르게 해야 실물처럼 흐른다 (CORRECTION 1) [우리].  층③ (SE 형상 변형 · R6) 의 근거로 쓰지 않는다 — 압입 · Heckel 카드 (`lee2025_heckel_…` · `var2026_…` · `mcgrogan2017_…`) 쪽.  B_NCM ≈140 GPa 는 우리 DEM NCM **영률** 140 GPa 와 숫자만 같다 (양 다름 · 그 출처로 쓰지 않음 · 규율 ⑥).

> 2026-11-12 추가 — `ai2011_rolling_resistance_contact_models_dem` [Ai11] (Ai · Chen · Rotter · Ooi, Powder Technol. 206, 269–282, 2011 · 2D PFC2D 원판 + 2D 광탄성 원판 실험 대조 · 압밀 · 기공 · 탈압 · 소성 입자 없음) — **구 · 원판 DEM 이 입자 모양을 못 담아 구름 토크로 대리한다는 원문 진술의 기준 리뷰**: 준정적 계에서 구름 저항은 *"particle shape (non-sphericity in 3D or non-circularity in 2D) and inter-particle bonds"* 의 효과를 대리하려 넣는다 (p.270) · 비원형성은 *"can also arise from large deformations of spheres or disks"* · *"It is of special importance in DEM modelling, when idealized circular or spherical particles are used"* (p.270) · 접촉 주변 소성 = 구름 소산의 *"major source"* (에너지는 *"within the solid at the location of the maximum shear stress"* 에서 · p.270).
> · 네 부류 (원문 이름): A *"directional constant torque models"* (식 8a · 대표 = Zhou 1999 [17] · 우리 LIGGGHTS `rolling_friction cdt` 와 같은 꼴 [카드 대조]) · B 점성 (식 9) · C 탄소성 스프링–대시포트 (식 10–20 · 이 논문의 일반 모델 · 되굴림 가지 · 감쇠 스위치 f) · D 접촉 무관 (*"violating equilibrium"* · 제외).  ⚠ 'elastic-plastic' = **회전 방향 토크–각** 고리의 이름 — 법선 접촉 소성 (Thornton–Ning · EEPA) · 입자 형상 소성과 다른 것.
> · 'CDT' 낱말 · '모양이 하중에서 안 변한다' 는 직접 문장은 원문에 없다 — 이 논문은 CDT 의 원전이 아니다 (분류 · 평가 · 일반 Model C 의 원전).  3D 계산 0 (*"the general conclusions are also applicable to 3D systems"* 한 문장 · p.269) · 재료 = 고무 같은 광탄성 원판 (E 4 MPa · 표 1 은 40 MPa) → 값 전이 금지.
> · 우리 쪽 [카드 추론]: MPM 은 모양 · 큰 변형 · 소성을 형상으로 풀어 이 대리 매개변수가 필요 없다 (층③ · R6) · DEM 쪽 μ_r 은 18 배 연화 (재배열 · 입계 미끄럼 · 미세 파괴 대리) 와 별개인 **두 번째 대리 매개변수**다 (모양 · 큰 변형 · 접촉 주변 소성 · 점착).

> 2026-11-12 추가 — `heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct` [Heenan20] (Heenan · Wade · Tan · … · Brett · Shearing, *Adv. Energy Mater.* 10, 2002655, 2020 · 실험 영상만 — 역학 · 압력 · 모델 0) — ★ **조건 R7 (AM 출발 상태) 의 1 차 자료: 캘린더링된 상용 NMC811 시트에서 사이클 전 입자의 ≈⅓ 이 이미 결함** — Table 1 (나노 CT 126 nm · 158 / 401 입자): 결함 없음 69.8 · 65.8 % → 결함 30.2 · 34.2 % · 균열 다섯 범주 26.0 · 33.9 % · 쪼개짐급 (bisect · multi-prong · prong & shatter · shatter) 18.4 · 24.7 % [카드 산술] · 분리막 (= 캘린더 롤) 쪽 > 50 % (Fig. 1c 마지막 두 칸 56.6 · 64.7 % [판독]) · 저자 해석 = 시트 인쇄 · 캘린더링 (압력 *"not known to the authors"* p.4) · 원분말은 *"minimal particle cracking"* ([18] · 2차 인용).
> · 우리 쪽: 'AM t = 0 무손상' 은 **압밀 전 분말** 에만 쓰고, 압밀 뒤 결함은 Auerbach 사후 분류가 **만들어야 할 결과** — 7 범주 ↔ Lawn 사다리 (미세균열 ↔ 1–3 P_c · bisect / multi-prong ↔ 11 P_c · shatter ↔ 32 P_c) 대응은 카드 해석 · 결과 전 대조 항목 = 입자 비율 · 누르는 면 쪽 집중 · 범주 비 (방향 · 꼴만 — 롤 캘린더링 · 액체계 · SE 없음 · 압력 미상이라 절대값 전이 안 됨).
> · ⚠ 고른 의도의 *"캘린더링 중 AM 전위 활주"* 는 원문에 없다 — 'dislocation' 은 p.2 에 한 번, *"the cracking and separation of primary particles"* (운전 중 · [19]) 의 뜻 · 원문의 '소성' 은 Al 집전체 항복 (입자가 박힘 · p.4) 뿐 → AM 소성 근거로 인용 금지 (`wheatcroft2023_…` L199 = 카드 문제) · 2차입자 내부 공극 13.5 % (사이클 전 · 32 nm) 는 아래 G 축 [Heenan20].

> 2026-11-12 추가 — `du2025_dem_fem_force_chain_collector_damage_calendering` [Du25FC] — **'DEM 은 형상을 못 바꾼다' 를 연속체로 넘겨 메우는 한 방향 꼴 — 그리고 그 비용.**  입자 = 단단한 구 (EEPA λp 0.96 = 제하 강성 25 배 · 소성은 접촉 법칙 안) · PVDF = γ · f₀ 매개변수 · 집전체 = DEM 에서 단단한 stl → 접촉력 (법선 + 접선) 을 axdt 로 ANSYS Al 박 RVE (100 × 100 × 17 µm · C3D8R · 정적 · 3 µm 일대일) 에 **압력 단계마다 따로** 넘김 · 원문 한계 문장 *"DEM has limitations in describing the macroscopic mechanical behavior of materials (e.g., stress distribution, continuum deformation of materials)"* (p.2) · *"the simplified particle interactions and spherical morphology in the DEM model yield fewer compact contacts and simulated volume loss"* (p.7) · *"the platen-based DEM model cannot capture the full dynamics of calendering"* (p.16).
> · ★ 비용: FEM 변형이 DEM 으로 돌아오지 않는다 — '박힘' 이 DEM 입자–면 겹침 (≤ 0.847 µm · 그림 9 색 막대) 과 FEM 구멍 (≤ 1.84 µm) 둘로 갈린다 (2.2 배 [카드 산술]) · 실험 CLSM 구멍이 6 칸 중 5 칸 더 크다 (본문은 '계산이 실험보다 크다' 로 적음 · 그림 8n–o [판독]).
> · ★ 힘 사슬 (DEM 고유 관측량 · frame[5]) 의 정의 함정 넷: '밀도' = 모든 접촉 쌍 (23,940 → 41,816) · '강한 사슬 몫' 21.49 → 9.73 % = f > 1 의 **수** 몫 (같은 그림의 P(f) 로 재현 안 됨 — f 1.08–1.42 세 칸만 0.128) · F′zz +0.048 → −0.03 = z 쪽 접촉 몫 감소 (원문은 '수직 정렬' 로 읽음) · σzz (식 9 · Love–Weber 꼴) = 판 압력의 0.095 (40 %) [판독 · 카드 산술] — 같은 꼴의 `zhang2026_xct_dem_cathode_calendering_peel_calibration` 은 ≈1.0.
> · 우리 쪽: MPM DO-NOT ② (AM 하중 분담) 의 문헌 값은 여기 없다 (상별 · 쌍 종류별 하중 몫 0) — 우리 f_AM (b) 상별 virial 은 이 논문 식 9 를 입자 상별로 나눈 것과 같은 꼴 (원자료 *"on request"*) · `he2026_dem_calendering_inhomogeneity_areal_density` L99 · L100 의 입자–Al 마찰 0.61 / 0.12 / 0.65 · JKR 1.5 J/m² 는 이 논문에 없다 (카드 §0-1).

> 2026-11-12 추가 — `brodu2015_multiple_contact_dem_dense_granular` [Brodu15] — **'DEM 은 형상을 못 바꾼다' 의 가장 싼 우회: 형상을 들고 다니지 않고 해석 탄성 변위로 '새 접촉' 만 만든다.**  원문 *"two key effects that are not taken into account in traditional DEM: (i) shape deformations induce the formation of new contacts; (ii) every contact force is affected by other contact forces in its vicinity"* (p.1) · *"Particle shape deformations are computed with analytic linear elasticity calculations"* (FEM 없음 · p.1) · 접촉점 = 변형된 표면 위치 (구에 투영 안 함 · 그림 2) · 관성 = 구 그대로 (*"recomputing the inertia matrix … would be very costly"* p.3) · 비용 O(ZN).
> · 탄성 전용 (소성 · 모양 기억 0) — 우리 MPM 고유 (소성 형상 · 공극 메움) 을 대신하지 못한다.  식 (1) 의 기준 γ = 0.5 (ν 0.5 무한 공간) / 1 (반무한) — 우리 MPM ν 0.49 와는 '거의 비압축' 만 닮음.
> · ★ 검증 표적 후보: 3D 탄성 알 514 개의 접촉력 · Z · 판 힘 실측 ([8]) — 입자별 속도장 MPM (후보 A′) 의 접촉 표현이 binary (0.43) ↔ 결합 (1.00) 중 어디에 오는지 재는 외부 자료 (자료 공개 · 알 크기 · 판 면적 [미확인]).

> 2026-11-12 추가 — `thorntonyin1991_oblique_impact_elastic_spheres_adhesion` [TY91] (Thornton · Yin, Powder Technol. 65, 153–166, 1991 · 명시 DEM 두 구 비스듬한 충돌 · 재료 이름 없는 탄성 구 R 100 µm · E 70 GPa · μ 0.35 · 접착 계산 γ 0.2 J/m² · 압밀 · 소성 · 다입자 0) — **접촉 법칙 층의 접선 이력 · 접착 원전 (탄소성 아님).**  원문 *"restricted to elastic spheres (plastic deformation at the contact is not considered)"* (p.1) — `pfeffer2001_dry_particle_coating_engineered_particulates` L302 의 '탄소성 접촉' 표기는 원문과 다르다 (카드 §13) · 법선 소성은 같은 그룹 7 년 뒤 `thorntonning1998_adhesive_elastoplastic_contact`.
> · 접선 = Mindlin–Deresiewicz 를 Thornton–Randall 증분 규칙으로 (식 7–15 · θ · 되돌림 점 T\* · T\*\* 갱신 · θ = 1 규칙) → 완전 탄성 · 무감쇠에서도 미세 미끄럼 · 강체 미끄럼 소산 (그림 4b · 그림 6 소산 최대 0.25 · 70° [판독]) · 법선 일은 다 돌아옴 (p.4).  우리 LIGGGHTS `tangential history` = 식 (18) 처음 강성 8G*a + Coulomb 자름 [다른 카드 `boschpadros2014_dem_liggghts_msc_thesis` L186 · L192] — θ 미세 미끄럼 없음 [카드 해석].
> · 접착 접선 = JKR + Savkoor–Briggs 벗김 (Tc 식 40) 뒤 T = μ(P + 2Pc) (식 42) · P < −0.3Pc 에서 식 (52) — PET 단섬유 마찰 (Pc 1.6 µN 실측) 대조에서 μ 를 기준마다 고름 (0.35 · 0.30) · 저자 *"not a rigorous solution, due to the approximations in existing theories and the speculative nature of the proposed sliding criteria"* (p.14).
> · 우리 쪽: 형상 · 소성 · 조밀 영역에 대한 말이 없다 → 층③ (R6) 근거 아님 · 접촉 법칙 층 (D0 접선 · A′-0 분리 · 미끄럼 규칙 · C′ 의 접선 반쪽) 근거.  랩 표준 (순수 SE 10–13 % · 1.64 g/cm³) 옆에 놓을 숫자 없음.

> 2026-11-12 추가 — `lyu2026_two_layer_gradient_electrode_calendering_dem_fem` [Lyu26TL] — **'DEM 구 → FEM' 넘김이 형상 · 역학을 하나도 옮기지 않는 꼴 (전기화학 쪽).**  넘김 = AM 중심 + 반지름 → 자체 Java 재구성 → 구 → COMSOL 양극 영역 (*"the spatial coordinates and radii of all AM particles are exported from the DEM simulation"* p.2) · CBD 는 전해질과 한 혼합상 · 접촉력 · 응력 · 겹침 처리 · 누른 채 / 뺀 뒤 · 20 × 20 µm 창 (DEM 50 × 50 µm 에서) 고른 법 미기재 · 원문 한계 문장 *"using either method alone is insufficient to capture both mechanical and electrochemical aspects"* (p.2) · *"the application of the PBM model ignores the viscoelastic and adhesive properties introduced by the binder in actual electrodes"* (p.10) — 구 · 형상 고정 · 소성에 대한 말은 없다.
> · ★ 소성을 **뺀** 예: E_AM 142 · ρ 4.75 를 [62] (`sangros2019_dem_calendering_lib_electrode` · Thornton–Ning 항복 · 나노압입 보정) 에서 빌리면서 AM 접촉은 항복 없는 Hertz–Mindlin (식 A3) · 치밀화 = *"AM particle rearrangement driven by contact mechanics is the primary dominant mechanism"* (p.6) + CBD 결합 변형 · 파단 · 두 단계 압연의 *"partial elastic recovery ("springback")"* (p.7) 는 숫자 없음 (3D 렌더 판독 ≈ +19–22 % · 낮은 신뢰) → 이 되돌아옴은 탄성 (AM Hertz · 결합) 에서만 나온다 [카드 추론].
> · 우리 쪽: MPM 고유 (SE 소성 형상 · 공극 메움) 에는 아무것도 주지 않는다 · 역학 쪽 DEM → FEM 넘김 선례는 위 [Du25FC] (접촉력 → Al 박) — [Lyu26TL] 은 같은 '한 방향 기하 넘김' 을 수송 쪽에 한 판 (우리 STEP2 → STEP3 · DEM → 접촉망과 같은 부류 · 무른 상을 혼합상으로 녹이는 것은 수송 상인 우리 SE 에는 못 쓴다).

> 2026-11-13 추가 — `wensrich2012_rolling_friction_shape_contact_eccentricity_dem` [WK12] (Wensrich · Katterfeld, Powder Technol. 217, 409–417, 2012 · DOI 10.1016/j.powtec.2011.10.057 · PFC3D 3D · 지름 4.6–5.2 mm · G 10 MPa · 중력 안식각 150 런 · 실험 · 압밀 · 소성 없음) — **'구 DEM 은 모양을 구름마찰로 대리한다' 의 대리 크기를 잰 논문 (`ai2011_rolling_resistance_contact_models_dem` 의 3D 이웃)**: *"Practically this means scaling of particle size and stiffness, and idealisation in the form of spheres and simplified contact mechanics"* (p.409) · *"Shape is an expensive thing to model in DEM, and so rolling friction is typically used in an effort to model this effect"* (p.409) · *"Without any physical basis, the coefficient can only ever be considered a 'tuneable parameter'"* (p.416).
> · 대리의 크기 [판독 · 벡터 · 카드 산술]: 같은 '등가' μ_r (식 9 μ_r ≈ ⟨e⟩/R_r · 이중 · 삼중 점묶음) 에서 구 + 모델 C 구름마찰의 안식각이 **4.1–10.9° 높다** (원문 *"up to 10°"*) · 같은 안식각에 드는 μ_r 은 추정의 **0.35–0.59 배** (구 μ_r 0.18 줄 8 칸 — 원문 *"approximately half"* · 나머지 줄은 점묶음 범위 밖) · 원인 = 모양은 회전을 *"create or encourage"* 하기도 하는데 구름마찰은 늘 막는다 (p.412 · p.416).
> · 우리 쪽 [카드 추론]: 고정된 비구형 (겹친 구) 조차 구 + 구름마찰과 같지 않다 → 하중에서 형상이 바뀌는 SE (R6) 는 더 멀다 — MPM 이 형상을 푸는 근거의 문헌 한 줄 (정성 · 모양 고정 · 중력 · 5 mm).  ⚠ 모델 C 의 *"elastic–plastic"* = 구름 토크 (회전 스프링 + 한계 미끄럼) — 입자 소성 · Thornton–Ning 법선 항복과 다른 것.  ⚠ 원문 Fig 6 의 oblate 선은 원문 식 (9) · (12)–(15) 재계산보다 AR 3 에서 ≈0.11 높다 (prolate 는 ±0.005) — 회전 타원체 μ_r 를 옮길 때는 재계산값 (카드 §3-4).

> 2026-11-16 추가 — `xu2023_dem_bonded_particle_fracture_calendering` [Xu23BPM] (Xu · Paredes-Goyes · Su · Scheel · Weitkamp · Demortière · Franco, *Batteries & Supercaps* 6, e202300371, 2023 · DOI 10.1002/batt.202300371 · 3D LIGGGHTS 수정판 + 결합 입자 모델 (BPM) · 액체 LIB NMC111 : C65 : PVdF 96 : 2 : 2 · **SE 없음** · 평판 0–157.7 MPa 압축 + 같은 속도 되돌림 · 실험 = 롤 압연 + 나노 XCT 41 nm) — ★ **AM 파괴 판정 축 (조건 R7): '>120 MPa → bond 파단 >10 %' ([He26Cal] L690) 는 고른 2 차 입자 하나에 대한 추측 기준이다.**  원문 *"we can speculate that in the model, secondary particle cracking occurs when the number of broken bonds is approximately above 10%, i.e., when the applied pressure is approximately above 120 MPa"* (p.8) — 근거 = 그 입자 (등가 지름 11.96 µm · 1 차 구 426 · 결합 1748 · 90 % 선 통과 ≈122 MPa [판독]) + 나노 XCT 의 '80 MPa 온전 · 150 MPa 균열' (정성).  전극 전체는 50 · 100 · 150 MPa 에서 1.8 · 4.5 · 11.1 % (p.7) → 10 % 통과 ≈144 MPa [판독] · 같은 40 % 압축에서 윗면 입자 ≈9 % ↔ 집전체 쪽 입자 ≈46 % [판독 그림 S7b · S6b].  ⚠ [He26Cal] 의 번호 e202300525 ↔ 원문 e202300371.
> · 결합 모델: 같은 2 차 입자 안에서 처음 맞닿은 1.59 µm 1 차 구 쌍에 원기둥 결합 (Potyondy–Cundall [51]) · 힘 증분 식 (4)–(5) · 보 이론 최대 응력 식 (6)–(7) · σ_n ≥ 0.1 GPa 또는 σ_t ≥ 0.038 GPa 이면 끊김 (SI 표 3 — 본문은 'σ_cn = σ_ct' · '결합 E = 입자 E' 라 적어 둘 다 어긋남) · 결합 감쇠 없음 · 1 차 구 사이 SJKR 이 있어야 응집체가 선다 (저자 고백 p.4) · 강도 미보정 (매개변수 연구 그림 S3 · 단위 인쇄 없음) · 런당 2–9 일 × 28 코어.
> · 우리 쪽: 같은 자리 (압밀 DEM 안의 AM 파괴) 를 **다른 양**으로 — 이 논문 = 2 차 입자 **안** 결합 끊김 몫 (계산 중 · 역학 되먹임) ↔ 우리 Auerbach = 입자 사이 접촉력 ÷ P_c 의 **사후** 등급 · f_intact (파괴 → 전도) 대응은 없다 (수송 0 · FEM 은 '미래').  가져올 것 = 위치 · 크기별 손상 보고 꼴 (그림 S8 세 겹: 아래 −17.3 · 가운데 −7.5 · 위 −9.8 % [판독 · 카드 산술] · 그림 S5 큰 입자 먼저).
> · 층③ (형상) 쪽: *"This may be due to the inability of the simulation to capture the plastic behavior exhibited by the electrode during this process since we use an elastic contact model."* (p.7 · 80 MPa 에서 모의가 실험보다 +9.5 %p [판독]) · 입자 E_p 5 GPa = 최대 압력에 맞춘 값 (같은 그룹 앞 논문 135 · 200 GPa 의 1/27–1/40 [카드 산술]) — 우리 SE 18 배 연화와 같은 인식론 (값 대조 아님) · 같은 런의 기공률 · 압축도 · 되돌아옴이 고체 부피 보존 하나로 맞지 않는다 (그 카드 §3-9).

> 2026-11-16 추가 — `chouchane2021_innov_webapp_stochastic_generation_meshing` [Chouchane21] — **'압연' = AM–AM 겹침 ↑ · 기공 ↓ 입력의 확률적 구조** (*"one can increase the AM-AM overlap and decrease the porosity to have a more packed structure"* p.1453 · 반쪽 전지 예 기공 30 % + 겹침 20 vol% p.1455) — 구가 서로 파고들 뿐 형상 · 부피 보존 흐름 · 힘의 균형이 없다 · 입자는 구 (비구형 = *"will be considered in the future"* p.1456).
> · 우리 쪽: 겉모양은 DEM δ 겹침 대리 · ε_sphere 관례와 같지만 이 구조의 기공은 **결과가 아니라 입력** — INNOV 계열 구조 위 수송 값을 우리 압밀 구조와 견줄 때 '역학으로 나온 구조 (CGMD · DEM) 인가 · 생성기 구조인가' 를 먼저 적는다 (frame [5]: 이 논문은 형상 · 역학 어느 반쪽도 갖지 않은 넘김 층).
> 2026-11-16 추가 — `ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation` [Ebner13] — **NMC 는 소성 없이 깨진다 (실측 · 정성 · 숫자 없음)**: ≈2000 bar (200 MPa 명목 롤) 에서 *"increased numbers of fractured large particles"* (그림 1i–j) · *"When the NMC particles can no longer redistribute under compression, they absorb the force and crack"* (p.847) — 재배열이 막히는 φ_NMC ≈ 0.59–0.63 [카드 산술 · 식 1] 근처 = 우리 조건 R1 (AM 하중 분담) → R7 (AM 파괴) 순서의 실측 정성 근거 (DEM Auerbach 판정 · MPM AM 강체 가정의 한계 표지) · 본문 · SI 에 'plastic' · 'deform' 0 회 · 분할 (식 S8 근접 병합 + 메운 복셀 복원) 이 균열 입자를 셀 수 있게 하지만 수 · 분율은 보고 안 함 · 액체 LIB · 롤 · 뺀 뒤.

> 2026-11-16 추가 — `ge2022_xct_initial_structure_dem_calendering_nmc333` [Ge22] — **실측 출발 구조여도 입자는 구 · 소성은 접촉 법칙 (EEPA) 안의 겹침 대리.**  원문 *"The slight discrepancy may be due to plastic deformation and breakage of AM particles in calendering experiments, which was not captured in the simulation results here [12]. Another cause for discrepancy reason is the non-uniform, non-spherical shape of AM particles, which cannot be captured by current DEM simulations."* (p.7) · *"spherical particle approximations were used in this work, and the effect of particle fracture is not considered. These limitations may affect model prediction, especially under high calendering pressures."* (p.9).
> · 응력 텐서 (식 38 · 부피 평균) [판독 Fig 11]: σzz 13.7 · 26.3 · 76.5 MPa (300 · 600 · 2000 bar) = 명목 판 압력의 0.455 · 0.439 · 0.383 [카드 산술 — 원문은 판 압력과 견주지 않는다] · 측압 비 (σxx+σyy)/2σzz 0.16 → 0.54 · 직물 편차 Φ′zz −0.018 → −0.04 [인쇄] — [Song25CT] σzz ÷ 판 응력 0.51–0.57 · 우리 MPM 의 부피 평균 σzz 희석 (wallP 1.08 ↔ 0.09 GPa) 과 같은 부류 → 부피 평균 응력은 판 반력과의 비를 함께 적는다 ([Zhang26XCT] 는 198.5 MPa @200 MPa 로 맞음).
> · 우리 쪽: MPM 고유 (형상 소성 · 공극 메움) 에 값은 주지 않고 '구 DEM 이 못 잡는다' 는 원문 문장만 (frame[5] 의 독립 확인 · 같은 계보 [Zhang26XCT] · [Xu23BPM] · [Lyu26TL]) · ⚠ EEPA λp · f₀ · k_adh · 표면에너지는 원문에 값이 없다 (μ 0.25 · μ_r 0.01 · e 0.5 만) — [He26Cal] · [Du25FC] 가 이 논문에 단 EEPA 값 · COR 0.25 의 귀속은 원문과 맞지 않는다 (카드 문제 · 그 카드들은 고치지 않음).

> 2026-11-16 추가 — `stershic2015_fabric_tensor_calendering_nmc_xct_dem` [Stershic15] — **구 DEM 은 압연의 접촉 '방향' 진화를 못 낸다 (실측 대조)**: CT 다섯 접촉 판정 (구 · 타원체 중심 벡터 / 접촉 법선 · 복셀 중심 벡터 / 접촉면 법선) 이 모두 0 → 2000 bar 에서 접촉이 수직 − · 수평 + (*"very likely, this is the true effect imparted on the cathode assembly by calendaring"* p.546) ↔ 같은 입도의 LIGGGHTS 헤르츠 구 (E 113 GPa · μ 0.15 / 0 · 연화 없음 · CBD 없음) 는 90–94 % 에서 수직 + · 수평 + · 대각선 − (작음) · 96 % 만 같은 방향 (아주 작음) — *"using a DEM model of this type has limited utility"* (p.546) · *"the common discrete element method model for this problem falls short"* (p.548) · 원인 후보 = 초기 배치 · 구 압축 · 부착 / 반데르발스 · 형상 (다구) · **파쇄** · 마찰로 못 고침.
> · R7 근거 사슬 ⚠: '큰 입자 = 접촉 많음 = 잘 깨짐' 은 서술 (교과서 [36] Pöschel–Schwager) + CT 그림 한 장 (Fig 8 · 92 % · 2000 bar · 금 간 입자 단면 ≈14–33 µm [판독]) — 크기별 접촉 수 · 파쇄 통계 · 접촉력 없음 · [Zhang26XCT] 가 ref 30 에 실은 '접촉력이 훨씬 크다' · '작은 입자는 재배열 · 미끄럼' 은 이 원문에 없다 · X-CT 관측의 원전 = [Ebner13] · 파쇄 모형화의 맞바꿈 (질량 보존 ↔ 겹친 파편의 거짓 'fissile' 에너지 [24, 26, 36]) = 파편 입자를 만드는 DEM 의 몫 (우리 DEM 의 Auerbach 판정은 입자를 쪼개지 않고 f_intact · frac_severe 로 σ 에 되먹이는 판정 — CLAUDE.md).
> · 우리 쪽: frame[5] 의 독립 확인 (구 · 탄성 접촉만으론 압연 접촉 진화가 안 나온다 → 형상 · 파쇄 필요) · 값 전이 0 (액체 LIB · 연화 없는 헤르츠 · CBD 없음 · CT = 뺀 뒤 ↔ DEM = 누른 채).

> 2026-11-16 추가 — `sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` [Sonzogni24] — **응집-소성 '껍질' 접촉 법칙이어도 입자는 강체 구**: 원문 *"Each particle is considered as a rigid element"* (p.2) · 실험과의 어긋남을 *"the rather crude assumption in simulations that the binding material does not deform and remains attached to the particles as a plastic layer. In reality, the binder is unevenly distributed in the pore space and deforms with compression [29]. Furthermore, at high pressure levels, the active particles may also deform and break"* (p.7) 로 적는다 — 소성 = 항복 겹침 δ_e (0.40 µm) 뒤 거듭제곱 경화 ζ 0.15 · 제하 = 코어 k₂ (영구 겹침) · 이력 당김 한계 (식 4–9).
> · ★ 직물 부호: 롤 압연 중 F′zz 가 준다 (0.0277 → 0.0107 · C_r 0.43 에서 0 [판독 · 벡터]) — *"vertical compression is expected to induce new contacts along the vertical direction thereby increasing F′zz. This is what occurs when a granular material is subjected to triaxial compression."* · *"the calendering process cannot be reduced to simple compression"* (p.9) · 수직 접촉 다수가 인장 · 수평이 압축 (그림 8) · Z⁻/Z ≈ 0.41–0.43 일정.
> · ↔ 바로 위 [Stershic15]: 평판 · 헤르츠 구 DEM 은 CT 의 '수직 − · 수평 +' 접촉 진화를 못 냈는데, 이 논문의 롤 (마찰 전단) + 응집-소성 껍질 DEM 은 같은 방향 (F′zz 감소 · 수평 접촉 증가) 을 낸다 — 정성 · 방향만 (재료 NMC811 ↔ NMC111 · 직물 정의 · 상태가 다르고 CT 대조는 없다 [카드 추론]) · 원인을 전단으로 볼지 응집으로 볼지는 이 논문도 가르지 않았다.
> · 우리 쪽: frame[5] 의 독립 확인 한 줄 더 (구 DEM 은 형상 · 결합재 이동 · 파쇄를 못 한다 — 같은 계보 [Ge22] · [Xu23BPM]) · 우리 일축 평판의 F′zz 를 같은 정의 (식 18–19 · 공구 접촉 포함 / 제외) 로 그려 '단축 압축이 한 일' 을 자기 점검 (새 런 0) · AM 코어는 연화하지 않고 (k₂ ↔ Hertz E* ≈ 120–150 GPa [가정]) 껍질 k₁ = k₂/52 가 무른 쪽 — 우리 SE 18 배 연화와 다른 레버 (경화 지수 ζ 로 압밀 정도를 맞춤).

> 2026-11-16 추가 — `sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking` [Sakuda16] (Sakuda · Takeuchi · Kobayashi, Solid State Ionics 285 (2016) 112–117 · 실험 · 계산 없음 · 75Li₂S·25P₂S₅ 유리 + NCM111 (LiNbO₃) · 무탄소 75 : 25 wt · 330 MPa 상온 · 단면 SEM/EDX) — **NCM 은 NCM 끼리 맞닿은 곳에서 깨지고, 무른 SE 가 그 사이에 흩어지면 덜 깨진다 (정성 · 수 없음)**: *"Cracks are mainly observed where two NCM particles are in direct contact; cracking is rarely observed at the interface between NCM and the SE"* · 저자 기전 = 취성 NCM 의 고압 응력 집중 ↔ SE 가 *"deform by compression at a high pressure and have a lower elastic modulus of approximately 20 GPa [6,18]"* (p.116 · Fig. 2e · f) · SE d50 16 µm → 3.8 µm 에서 균열 *"dramatically decreased"*.
> · 우리 쪽: 조건 R7 · R1 의 정성 근거 — DEM 은 AM–AM 접촉을 Auerbach P_c 로 분류한다 ([다른 카드] `dang2019_nmc111_secondary_particle_flat_punch_fracture_strength` L24) = 같은 위치 규약 · 같은 침대에서 SE 입경만 바꿀 때 AM–AM 등급 몫이 오르는지를 방향 항목으로 (값 전이 0 — 균열 수 · 접촉력 · 단면 시편의 사이클 이력 [미확인]) · MPM 형태 대조: SE-4 단면 = 박힌 NCM + 연속 SE 기지 (유리 SE · 330 MPa · Fig. 2f) — SEM 형태 표적 하나 더 (정성 · 재료 다름).

> 2026-12-27 추가 — `cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem` [Cunez26] (F. D. Cúñez · R. Elawadly · E. Hintsala · W. Suk · Y. Li · Q. H. Tu, *EES Batteries* 2, 1176–1187 (2026) · DOI 10.1039/d6eb00095a · 실험 + DEM (LIGGGHTS · Hertz + SJKR)) — **성형압에 따른 촘촘해짐과 NMC 깨짐을 활물질이 지는 하중과 이을 수 없다.**  하중 몫 · 입자 응력이 없고, 성형한 양극에서 NMC 가 깨진 것을 본 자료 (단면 · 입도 · CT) 도 없다.  "300 MPa 위에서 깨지고 500 MPa 를 넘으면 나빠진다" 는 DEM 의 굴곡도와 셀 용량에서 미룬 말이다 (깨지지 않는다는 뜻은 아니다 — `doerrer2021_…` 은 250 MPa 에서 다결정 NMC811 의 깨짐을 단면으로 봤다).
> · ★ **쓸 것 = 2차 입자 하나의 평판 세기** (SEM 안 · 20 µm 평판 · 부서질 때까지 · 규약 0.7F/(πR²) = 2.8F/(πD²) · 상태마다 n 4 라고 적음 · ± 는 표준편차로 읽음) [판독 Fig. 2f]: 처음 216 ± 73 (NMC532) · 223 ± 53 MPa (811) → 1회 충전 36 ± 21 · 67 ± 5 → 1회 충방전 107 ± 42 · 89 ± 34 → 10회 88 ± 61 · 79 ± 38.  F/D² (계수 1) 로 맞추면 처음이 242 · 251 [카드 산술] 로 [Dang19] 211 (n 33) · [Wheat23] 평판 207 과 한 띠 (207–251 MPa) 다.  ⚠ 충방전 뒤 값은 **액체 전해액** 속 단일 입자의 것이고, 1회 ↔ 10회의 차는 산포 안이다.
> · 셀 (NMC532 : LPSCl : 탄소 나노섬유 48 : 48 : 4 wt% · Li 음극 · 셀 전체를 누름 · 유지 시간 · 탈압 · 운전 압력 · 셀 수 원문에 적혀 있지 않음): 300 · 500 · 700 MPa 에서 첫 방전 141 · 164 · 154 → "10th" 118 · 135 · 134 mAh/g [본문 Fig. 4g · "10th" 는 공개 자료의 아홉째 회차와 같다].  유지율은 700 MPa 가 가장 높고 (87 ↔ 83 · 82 % [카드 산술]) 그 셀은 ≈10 회를 넘기지 못했다고 적는다.  긴 충방전 자료 (SI V · VI) 는 다른 셀로 읽히며 [카드 해석 · 원문은 말하지 않음], 300 · 500 MPa 의 첫 방전이 ≈145 mAh/g 로 같다 [판독].
> · ⛔ DEM 값은 옮기지 않는다: 상대밀도 80.5 → 89.9 % (성형압 1 → 950 MPa · 누른 채) 는 정의와 분모가 없고, SE 는 소성 없는 구, 상자는 NMC 입자 하나 (6.7 vol% ↔ 실험 ≈28 vol% [공개 입력 파일 · 카드 산술]) 다.  굴곡도 1.220 → 1.262 [판독 Fig. 4b] 는 SE 의 이온 길이 아니라 **NMC 알갱이 접촉 경로**이고, 공개 스크립트에서 마지막 두 점 (550 · 950 MPa) 에는 상수 0.05 가 더해지고 평균에는 앞 압력 파일의 경로 길이가 남는다 (그대로 셈하면 공개 덤프에서 그림의 23 점이 되살아난다).  더한 값을 빼고 파일마다 제 경로만 평균하면 그 두 점은 1.197 · 1.176 으로 내려간다 [공개 파일 · 카드 산술 · 까닭은 파일에도 논문에도 적혀 있지 않음].  공개 입력은 강성이 실제의 10 배이고 (단위계의 차원 셈) 압력만 나눠 축에 적어 (50 MPa 까지 ÷ 10 · 그 위는 배수가 다름), 부서지는 세기와 눈금이 다르다 [공개 파일 · 원문에 말 없음].  고체 쪽 세기 (≈102 → 95 MPa) 도 DEM 값이며 저자가 정량 비교가 아니라고 적는다 (p.1185).
> · 우리 값과 견준 줄 [판정 안 함]: 우리 DEM (300 MPa 급 120 케이스) 의 AM_P–AM_P 중앙 접촉 F/D² 의 중앙값 109 MPa (25–75 % 75–134) 는 이 논문 처음 입자 평균의 0.43–0.45 배, NMC532 넷 가운데 가장 약한 것 (143 MPa · 공개 하중 자료) 의 0.76 배다 [카드 산술] — 우리 파편화 선 133 MPa (R 5 µm) 는 그 가장 약한 값 바로 아래다.  저쪽은 고립 입자 · 두 점 하중이라 다접촉 · SE 에 싸인 우리 침대의 깨짐 분율로 바로 옮기지 않는다.  우리 상별 virial AM 몫 0.794 와 견줄 값은 저쪽에 없다.
> · 우리 쪽 [제안]: 조건 R7 은 우리 AM 입자마다 최대 F/D² 분포를 평판 띠 (207–251 MPa · 산포는 [Dang19] Weibull m 4.8) 에 대어 깨질 분율을 먼저 적고, 압력 셋으로 누른 양극 단면에서 센 분율과 견준다.  DEM 한계 · 소성은 말 없음 (유보는 "DEM 회차 ≠ 전기화학 회차" 뿐 · p.1184).

> 2026-11-17 추가 — `ohashi2020_stress_distribution_composite_electrode_sulfide_assb` [Ohashi20] — **MPM DO-NOT ② (AM 하중 분담) 의 '상별 평균 응력' 문헌 계산값 (결합 탄성 연속체 · 위 [Du25FC] 줄의 '하중 몫 0' 자리 · DEM 접촉력 비 `martinbouvard2003_dem_composite_cold_compaction` N₂₂/N₁₁ 과는 다른 양)**: CT 형상 (100 MPa 누른 채 · LGPS + ZrO₂) 위 VOXELCON GPU 복셀 FEM (Hooke · Galerkin · ≈300 × 300 × 400 복셀 · 빈틈 0 · 상 경계 결합 · 한쪽 고정 / 반대쪽 100 MPa / 옆 roller + 가상 강판 · CT 형상에 **추가 100 MPa** 선형 중첩) — SE 평균 MPS **87.7 · 66.0 · 60.9 · 48.9 MPa** (ZrO₂ 19 · 42 · 55 · 67 vol% · E_SE 21.7 · E_ZrO₂ 200 GPa [판독 Fig 6b] · 본문 66 · ≈50) · 42 vol% 분포 SE 봉우리 ≈62 · ZrO₂ 봉우리 ≈128 · 평균 ≈153 MPa [판독 Fig 6a] → 평균 응력 정리로 ZrO₂ 축하중 몫 **≥ 0.29 · 0.62 · 0.73 · 0.84** [카드 산술 · 하한 · Voigt 0.68–0.95 와 Reuss = f 사이].
> · 우리 쪽 [카드 산술 · 같은 양 아님]: 우리 침대 φ_AM ≈0.62 자리 (G 절 [StallardJES22] 줄) 에 그들 55–67 vol% 를 직선 보간하면 ≈0.79 ↔ 우리 DEM 300 MPa 상별 virial 0.794 · AM–AM 0.675 — 숫자만 가깝다 (MPS 기반 σzz 몫 하한 ↔ 접촉망 · 상별 virial · 결합 탄성 ↔ 연화 강구 · E 대비 9.2 ↔ 104 · 100 ↔ 300 MPa · 빈틈 0 ↔ ≈15 %) → frame [4] 교차검증으로 인용하지 않는다 · 쓸 자리 = AM 이 하중을 지는 MPM (후보 A · A′ · B) 의 결과 전 대조 항목 ('SE 평균 축응력 ÷ 인가 vs 단단한 상 분율' · 탄성 기준선 표지) · 상별 응력 출력은 먼저 평균 응력 정리 (f⟨σ⟩_hard + (1 − f)⟨σ⟩_soft = P) 로 거른다 (그들 그림 6a 평균은 맞고 넓이 비 0.69 는 42 vol% 와 안 맞는다).
> · 층③ (형상) · 소성 쪽: 압밀 · 형상 변화 · 접촉 · 탈압 0 — 저자: *"Non-linear stress analysis is necessary to minimize the margin of error"* (p.9) · 소성 대신 E_SE 두 극단 (참밀도 DFT 21.7 ↔ 압분체 할선 0.3 GPa) 으로 막대 — 우리 DEM E_eff 1.35 · MPM 1.53 GPa 는 그 사이 (같은 양 아님 · frame [2]).

> 2026-11-17 추가 — `ohashi2021_am_youngs_modulus_ion_transport_voxel_fem_ct` [Ohashi21] — **같은 그룹의 둘째 '상별 평균 응력' 점 (결합 선형 탄성 · 400 MPa · E 대비 두 가지)**: 400 MPa 누른 채 CT (5 × 5 × 6 µm) 위 VOXELCON GPU 복셀 FEM (≈300³ · SE = 해상도 아래 빈틈을 품은 한 상 · E_SE 25.3 GPa = Li₆PS₅Br DFT (Deng 2016) 한 값 · 한쪽 고정 / 400 MPa / 옆 roller + 가상판 · 눌린 형상에 400 MPa 한 번) — 지르코니아 (E 대비 7.9) 22 · 39 · 52 vol%: SE 평균 MPS **291 · 234 · 196** · 지르코니아 **815 · 692 · 598 MPa** [판독 그림 8b · ±3 MPa] → 축하중 몫 **[0.43, 0.45] · [0.64, 0.68] · [0.77, 0.78]** (평균 응력 정리 아래 · 위 [카드 산술]) · 나일론 (E 대비 0.079) 29 · 61 · 75 %: SE 546 · 856 · 918 · 나일론 118 · 165 · 289 MPa → 나일론 몫 [0.03, 0.09] · [0.17, 0.25] · [0.43, 0.54] · Σ φ·MPS ÷ 400 = 1.01–1.12 (판독 일관).
> · 우리 쪽 [카드 산술 · 같은 양 아님]: [Ohashi20] 보다 같은 분율에서 SE 몫이 더 작다 (22 % 0.73 ↔ 19 % 0.88 · 52 % 0.49 ↔ 55 % 0.61 — 원인 가를 수 없음) · 우리 φ_AM ≈0.62 는 범위 (≤ 52 %) 밖 → 보간 · 외삽하지 않는다 · 52 % 의 [0.77, 0.78] 이 DEM 300 MPa 상별 virial 0.794 · AM–AM 0.675 옆에 있다는 것 이상을 말하지 않는다 (E 대비 7.9 ↔ 104 · 400 ↔ 300 MPa · 결합 탄성 ↔ 연화 강구 · frame [4]) · 쓸 자리 = 후보 A · A′ 의 결과 전 대조 (하중 몫을 두 한계 꼴로 보고) · 단계 3 의 시험 거리: 원문 *"Because nylon and SE are continuous in a FEM, the increase in the strain of the SE induces an increase in the strain of an adjacent nylon"* (p.6) — 결합 가정이 무른 상 응력을 올리는 사슬 → 입자별 장 (분리 · 미끄럼) 이 그 크기를 가른다.
> · E 축 · 소성 쪽: E_SE 25.3 (치밀 결정) 한 값 — 같은 그룹 압분체 할선 25–250 MPa (`kodama2020_…`) · 0.3 GPa ([Ohashi20]) 로 보면 나일론 2 GPa 는 SE 보다 단단하다 → 'LYA 에서 SE 로 응력 집중' 은 E_SE 선택에 묶임 [카드 추론] · 압밀 · 형상 · 접촉 · 탈압 0 — 저자: *"SE particles must undergo plastic deformation (crushing) to be densified"* (p.4) 인데 계산은 선형 탄성 · 모형 선택 이유 = 해상도뿐 (*"applicable for low resolution dataset"*, p.3) · DEM 한계 진술 없음.

> 2026-12-24 추가 — `zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode` [Zhou25NAT] (Zhou · Huang · Zhong · … · Bo, ACS Energy Lett. 10, 4304–4312, 2025 · 실험 + 2D 선형 탄성 유한요소 · DEM 0) — **상별 응력처럼 보이지만 하중 몫은 주지 않는 라만 응력 지도**: 코팅 NCM83 : LPSC : 탄소 나노섬유 68 : 30 : 2 (375 MPa 10 min 성형 · 15 MPa 사이클) 를 **적층압을 뺀 뒤** 공초점 라만으로 훑어 LPSC 의 ≈429 cm⁻¹ 띠 이동을 압축 보정선 (5.393 cm⁻¹/GPa) 으로 환산했다 — 지도 평균 −0.67 (사이클 전) → −0.89 (4.2 V) → −0.79 GPa (2.5 V) [판독 · 음수 = 인장] · 부피가 안 변하는 LTO 대조 +0.05 · LCO +0.07 GPa · 사이클 전 영점이 셀마다 −0.67 · −0.20 · −0.16 으로 갈린다. 활물질 응력은 잰 값이 없고 계산 그림에만 있다 (NCM 평균 −3.5 GPa · 2D · 첫 충전 뒤 [판독]).
> · 우리 쪽 [같은 양 아님]: 우리 DEM 300 MPa 상별 virial 0.794 · AM–AM 0.675 옆에 놓을 숫자가 **없다** — 압력 0 · 한 상 · 응력의 뿌리가 누르기가 아니라 활물질 수축이다. 지도 평균은 MPM σ_y 0.30 GPa 의 2–3 배, 제조압 375 MPa 의 1.8–2.4 배라 탈압 뒤 잔류 응력의 표적으로도 쓰지 않는다. 하중 몫의 문헌 값은 위 [Ohashi20] · [Ohashi21] 그대로.
> · 쓸 것 ★ **사이클 부피 변화를 도달 용량의 함수로**: Table S4 (NCM811 의 Li 부분 몰부피 14 점 · 원전 de Biasi 2017) 를 이으면 170 · 190 · 200 · 213.5 mAh/g 에서 −2.0 · −2.7 · −3.5 · −4.8 % [카드 산술]. 우리 `--dv-pct 5.1` 은 이 표에서 ≈217 mAh/g 에 해당하고, 이 논문의 고체 셀 셋이 첫 충전에서 간 170 · 192 · 200 mAh/g 이면 2.0 · 2.8 · 3.5 % 다 · 둘째 사이클부터 되풀이되는 폭은 방전이 56–71 mAh/g 에서 끝나 ≈1.4–2.2 % 로 더 작다 ([Koerver18] 줄의 '어느 x 창인지 적는다' 를 숫자로 채움). 고유변형 코드의 회귀 시험값: 부피 −2.72 % · E 177.5 / 20 GPa 에서 외딴 입자 정수압 인장 0.25 (3D 구) ↔ 0.67 GPa (2D 평면 변형) [카드 산술] → 2D 응력을 3D 로 읽지 않는다.
> · 견줄 관측량: **덜 충전된 활물질 비율** — 라만으로 충전 상태를 본 셀은 다섯째 충전 끝의 평균이 많아야 ≈172 mAh/g (Fig. S12 의 시각 × 10 mA/g [판독]) 이고, 덜 충전된 입자 (≈65) 와 다 충전된 입자 (200–215) 두 무리로 놓으면 덜 충전된 쪽이 ≈20–30 % 다 [카드 산술 · 어림]. 우리 접촉망의 고립 활물질 비율과 방향을 견줄 거리이고, 같은 양은 아니다.
> · DEM 한계 · 소성 · 기공 · 제조압을 뺄 때: 말 없음 (선형 탄성 · 15 MPa 를 뺀 계산만).

> 2026-12-24 추가 — `zavaliangos2000_soft_hard_powder_mixture_static_cyclic_compaction` [Zava00] (A. Zavaliangos · A. Laptev, *Acta mater.* 48, 2565–2570 (2000) · DOI 10.1016/S1359-6454(00)00066-5 · 폐쇄 다이 실험 · DEM 0) — **납 (무름 · 63 µm) + 알루미나 (단단함 · 17 µm · 각짐) 혼합 가루를 0 ↔ 300 MPa 로 되풀이해 누르면 같은 최고 압력에서 같은 30 분을 유지한 것보다 촘촘하다 · 하중 몫과 되돌아옴은 재지 않았다.**
> · 원문 [Fig. 7 인쇄 표지]: 300 MPa · 30 분 상대밀도 D, 정적 → 1 Hz → 10 Hz = 알루미나의 몫 (고체 중) f 60 vol% 0.789 → 0.855 → 0.878 · 80 vol% 0.718 → 0.793 → 0.813 · 40 vol% 0.893 → 0.936 → 0.950 (10 Hz 는 Fig. 6 [판독] · 표지는 0.960).  40 vol% 에서 같은 밀도에 드는 압력은 정적이 1 Hz 반복의 1.56–1.70 배 (D 0.80–0.95 · Fig. 5 [판독] · 잰 점이 아니라 맞춤 곡선의 값으로 보임 [카드 해석] · 양 끝은 외삽), 잰 점을 이으면 1.4–1.6 배 (D 0.84–0.90 [카드 산술]).  60 · 80 vol% 에서 횟수가 열 배 늘 때 +0.024–0.026, 같은 1800 회면 1 Hz 와 10 Hz 가 0.003 안에서 같다 (Fig. 8 [판독]).
> · 하중 쪽: *"shielding the lead particles from transmission of pressure"* (p.2569) 는 추론이고 입자 응력 · 상별 하중 측정은 0 이다.  대리량 R = p_혼합(D) ÷ p_납(D) 는 300 MPa 정적에서 20 · 40 · 60 · 80 vol% 에 2.5 · 8.8 · 19 · 34 (Fig. 7 [판독] · 80 vol% 는 납 자료 밖 외삽).  40 vol% 를 D 0.80–0.85 에서 보면 3.5–5.3 (0.80 은 외삽) 으로, 같은 정의인 `martinbouvard2003_…` 의 K (같은 크기 구 DEM · ≈1.6) 보다 2–3 배 크다 — 작고 각진 단단한 입자와 납의 크리프가 섞인 값 [카드 해석].
> · 우리 쪽 [재료 · 상태가 달라 판정 안 함]: 300 MPa 무른 상만의 기공 납 0.7–1.7 % ↔ 우리 순수 SE DEM ≈10 % (ε_union · 랩 10–13 % · 1.64) · 섞은 뒤 (정적 30 분) 60 · 80 vol% 21 · 28 % ↔ real_14 15.6 % (DEM · ε_sphere · 누른 채 · 고체 중 AM ≈73–74 %) → 무른 상은 납이 더 잘 눌리는데 섞으면 우리가 더 촘촘하다 (단단한 쪽이 그들은 3.7 배 작고 각짐 · 우리는 4–12 배 크고 구).  단단한 골격의 부피 몫 f·D 는 그들 80 vol% 0.57 (정적) → 0.63–0.65 (반복) ↔ 우리 φ_AM ≈0.62 [카드 산술 · 숫자만 비슷 · 모양과 크기 분포가 다름].  Heckel 꼴 P_y 는 40 vol% 에서 정적 391 ↔ 1 Hz 227 MPa (75–450 MPa) · 납만 27 MPa (12.5–50 MPa) [카드 산술] ↔ 우리 DEM 순수 SE 138 MPa (구간 · 유지 시간이 달라 나란히만).  우리 DEM 상별 virial 0.794 · AM–AM 0.675 옆에 놓을 하중 숫자는 이 논문에 **없다**.
> · 쓸 것 ★: 우리 침대에는 압력을 뺐다 다시 누르는 경로가 없다 → 단계 6 결과 전 대조 항목 후보 = "0 ↔ 300 MPa 10 번 ↔ 한 번: 순수 SE 는 차이가 시드 산포 안 · 복합은 기공이 줄고 그 폭은 AM 분율과 함께 커진다" (순서만 · 값은 목표 아님 · 매 회 봉우리와 바닥 기공을 따로 적음).  AM 을 얼린 MPM 은 재배열의 몫만 뺀 대조다 (되풀이의 이득이 0 이어야 한다는 뜻은 아니다 · 압력이 바뀔 때마다 쌓이는 SE 소성은 남고, 수치 인공물과는 격자 크기 · 이완 시간을 바꿔 가른다) · 외부 기공 값을 받을 때 누름 횟수와 바닥 압력 칸을 더한다 (`kim2024_r2r_dry_…` 의 압력 이력과 같은 자리).
> · ⛔ 상대밀도의 상태 (누른 채 · 뺀 뒤) · 분모 · 시료 수 [미확인] · 세라믹이 많은 혼합은 반복 중 다이 벽이 약 60 °C 올라 정적과 온도가 다르다 (p.2569) · 같은 조건 값이 그림끼리 0.007–0.015 달라 20 vol% 아래의 이득은 쓰지 않는다 · ⛔ 60–80 vol% 의 *"almost half"* 와 결론 2 의 "세라믹이 많을수록 압력을 더 아낀다" 는 같은 밀도에서 확인되지 않았다 (확인된 것은 같은 압력에서 밀도 이득이 커진다는 쪽) · ⛔ "납만이면 이득 없음" 은 그림에서 거의 다 찬 300 MPa 한 점 · ⛔ 재배열은 다른 후보를 지워 얻은 추론.  DEM 한계 · 소성: 말 없음.

> 2026-12-27 추가 — `bouvard1991_percolation_coordination_binary_powder_mixture_size_ratio` [BL91] (D. Bouvard · F. F. Lange, *Acta metall. mater.* 39, No. 12, 3083–3090 (1991) · DOI 10.1016/0956-7151(91)90041-X · 구 약 10,000 개를 하나씩 쌓는 기하 계산 · 압밀 · 변형 · 힘 없음 · DEM 0) — **단단한 입자가 벽에서 벽까지 이어지기 시작하는 분율을 크기비로 주지만, 하중은 계산하지 않았다 ("이어진 망 안에서 접촉이 평균 셋이면 하중을 진다" 는 가정뿐).**
> · 원문 (R = r_행렬 ÷ r_개재물 = r_SE ÷ r_AM · R < 1 이면 AM 이 크다): R 0.33 · 0.5 · 1 · 2 · 3 에서 문턱 φ_p (전체 부피 기준) 0.219 · 0.223 · 0.185 · 0.114 · 0.081 [본문] = f_p (고체 기준) ≈0.36 · 0.38 · 0.32 · 0.20 · 0.14 [판독].  이어진 몫은 다섯 크기비가 개재물끼리의 평균 접촉 수 Z_ii 의 한 곡선 P_c = (1 − ((4 − Z_ii)/2)^2.5)^0.4 (식 12) 에 모인다 (같은 P_c 에서 점과 곡선의 Z_ii 차가 Z_ii 3.5 까지 0.2 안).  P_c 를 읽는 자로는 Z_ii 2.5 위에서만 쓴다: 그 위는 차 평균 0.015, 그 아래는 곡선이 거의 곧추서 많게는 0.49 다 [판독 · 카드 산술].
> · 하중 조건 = **가정**: 이어진 망 안 접촉 평균 3 → Z_ii ≈2.8 → P_c ≈0.88 → f 0.47 (φ 0.27) @ R 1 · f 0.23 (φ 0.14) @ R 3 (p.3090).  *"agrees well with the results of Lange et al."* 은 견준 값 · 분모 · 크기비가 없어 확인할 수 없다.
> · 우리 쪽: R = 0.083 (AM_P) · 0.25 (AM_S) 는 계산 범위 (0.33–3) 의 **아래 바깥**이다.  큰 AM 쪽 문턱 후보는 고체 기준 0.285 (저자의 R → 0 추정) · 0.36–0.38 (이 논문 · 접촉을 센 가운데 구역의 조성으로 고쳐 읽으면 0.41–0.43 [카드 산술]) · ≈0.48 (Oger 1986 · R 0.5 [판독 환산]) = 51 · 59–61 (64–66) · 70 wt% [카드 산술 · 4.8 / 1.86] ↔ 우리 70 · 80 · 85 wt% = 0.475 · 0.61 · 0.69 → 80 wt% 부터 모두 위, **60 wt% (0.37) 는 위라고 말할 수 없다**.  같은 f 에서 AM–AM 접촉 수는 우리 3.91 · 4.92 · 5.36 (LHS-130 중앙) ↔ 이 논문 2.4–2.5 · 3.1–3.3 · 3.5–3.7 (R 0.33–0.5 [판독 보간]) — 누른 침대 · 겹침으로 센 접촉 · AM 두 크기라 우리가 많다 (값 대조 아님).  우리 DEM 상별 virial 0.794 · AM–AM 0.675 옆에 놓을 하중 숫자는 이 논문에 **없다**.
> · 쓸 것 ★: (a) 한 크기 구 침대에 표지만 무작위로 붙인 이어짐 코드 회귀 시험 — Z_ii = f × 전체 평균 Z · 시작 Z_ii ≈2 · 2.5 위에서 식 (12) (b) 0 → 300 MPa 로 누르며 AM–AM 접촉 수 · 이어진 몫 · 상별 하중 몫을 함께 뽑아 하중 몫이 Z_ii ≈2.8 에서 꺾이는지 매끈하게 오르는지 본다 — 이 논문이 가정으로 남긴 고리를 우리가 채울 수 있다 (c) 문턱을 적을 때 분모 (고체 · 전체) 를 함께 적는다 (같은 문턱이 0.32 ↔ 0.185).
> · ⛔ R < 1 의 문턱은 Oger 와 φ 로 0.06 갈리고 까닭이 없다 (원문은 Oger 쪽이 크기비의 효과를 전기 전도 측정으로 확인했다고 적지만 어느 크기비에서 쟀는지는 적지 않았고, 이 논문의 R < 1 에는 견준 실험이 없다) · 더 키우면 (R → 0) 고체 기준 0.285 로 되내려간다는 것은 저자의 추정뿐이다 → **AM 크기를 정하는 근거로 쓰지 않는다** · 문턱은 쌓는 방법에도 달린다 (같은 크기 구에서도 φ_p 0.146–0.185) · 분율마다 계산 한 번 (R 0.33 만 문턱 둘레에 충전을 여럿 놓았고, f 0.380 · 0.393 · 0.396 에서 P_c 가 0.64 · 0.39 · 0.75 로 흩어진다 [판독]) · 닫힌식 (13) 은 R 0.33 에서 Z_ii 를 최대 1.4 배 부풀려 우리 R 에 쓰지 않는다 · 누른 침대에 식 (12) 가 선다는 말은 시험하지 않았다.  DEM 한계 · 소성 · 제조압을 뺄 때: 말 없음.

> 2026-12-27 추가 — `sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric` [Sufian21] (A. Sufian · M. Artigaut · T. Shire · C. O'Sullivan, *J. Geotech. Geoenviron. Eng.* 147(5), 04021016 (2021) · DOI 10.1061/(ASCE)GT.1943-5606.0002487 · LAMMPS 3D · 강성이 같은 탄성 구 (흙) · 굵은 입자 약 4,000 개 + 가는 입자 · 등방 100 kPa 뒤 평균 응력 일정 삼축 · 실험 0) — **하중 몫의 정의 둘: 입자로 가른 α_p (평균 응력 p 가운데 가는 입자의 몫 · 식 1–4) 와 접촉 종류로 가른 β^cc · β^fc · β^ff (굵은–굵은 · 가는–굵은 · 가는–가는 접촉의 몫 · 합 1 · 식 12–14).**
> · 우리 값과 견준 줄 [정의 대조 · 값은 견주지 않음]: 우리 DEM 300 MPa 의 **AM–AM 0.675 는 β^cc 와 셈법이 같은 꼴**이다 (성분은 다르다: 우리는 σ_zz · 저쪽은 평균 응력 p · 저쪽 전단 시료 한 조건 (최대 ÷ 최소 지름 8.0 · 가는 입자 35 % · 빽빽함) 의 어림으로는 σ_zz 로 바꾸면 β^cc 가 약 0.08 커지고, 전단 전에는 이 차가 없다 [카드 산술]).  **상별 virial 0.794 는 1 − α_p (저쪽의 굵은 입자 몫) 로 읽지 않는다**: 식 (1) 은 섞인 접촉의 몫을 중심에서 접촉점까지의 거리에 비례해 나누고 (입자 안 평균 응력의 정의 · 지름 4 : 1 이면 큰 쪽에 0.80 · 12 : 1 이면 0.92 [카드 산술 · 구]), 우리 값은 AM 과 SE 에 반씩 나눈 것으로 보인다 (우리 다른 덤프 하나의 AM–AM 0.670 · AM–SE 0.276 · SE–SE 0.053 과 상별 0.809 가 0.670 + 0.276/2 = 0.808 과 맞는다 [카드 산술 · `luding2008_…` 210–211 줄] · 셈 스크립트는 열지 않았다).  위 [Ohashi20] · [Ohashi21] 의 상별 평균 응력 몫은 식 (1) 쪽과 짝이다.
> · 세는 법의 크기 (저쪽 자료 · 처음 등방 100 kPa · 누른 채 · 마찰 0 으로 다진 빽빽한 시료) [판독 · 카드 산술]: 최대 ÷ 최소 지름 14.3 · 가는 입자 35 % (고체 기준 이름값) 에서 굵은 쪽 몫이 0.10 (β^cc) · 0.37 (반씩) · 0.60 (1 − α_p) 이다.  축 변형 5 % 까지 전단하면 0.29 · 0.53 · 0.72 다.
> · 분율로 나눈 비 (가는 입자의 몫 ÷ 가는 입자의 고체 중 분율) [카드 산술 · 분율은 Fig. 1 판독]: 빽빽하고 가는 입자 30 % 이상인 처음 상태에서 1.07–1.18, 성긴 시료 (마찰 0.3 으로 다짐) 는 한 조건 (14.3 · 45 %) 만 1 을 넘는다.  강성이 같은 구라 우리 SE 가 제 몫보다 더 지는지는 말해 주지 않는다.
> · 쓸 것 ★ (단계 0 · 조건 R1): 우리 덤프마다 AM–AM · AM–SE · SE–SE 의 σ_zz 몫 셋 (합 1), 식 (1) 로 센 상별 몫, (AM 몫) ÷ (고체 중 AM 부피 분율) 을 함께 적고, 상별 몫을 입자에서 직접 센 것과 접촉 몫에서 셈한 것이 맞는지 본다.  입자 응력 ÷ 시료 응력의 기준선은 1 이 아니라 1 + e 다 (e = 빈틈 ÷ 고체 부피 [카드 산술]).
> · ⛔ Fig. 13 의 캡션은 윗줄과 아랫줄이 바뀌어 있다 (축 이름이 맞다 · Fig. 14 와 대조) · 저자의 결론 (하나로 정해진 문턱을 받치지 않는다) 은 선다.  다만 "완만한 전이" 는 최대 ÷ 최소 지름 14.3 빽빽한 시료의 전단 전에는 맞지 않는다 (가는 입자 25 → 30 % 에서 α_p 0.04 → 0.35 · 전단 뒤에는 0.01 → 0.12 로 완만하다 [판독 · 분율 다섯 점]) · ⛔ 값 전이 0 (p/G ≈3 × 10⁻⁶ [카드 산술] · 소성 · 한 방향 압밀 · 탈압 없음 · 조건마다 한 번).  관성수 10⁻⁶ 은 지름의 정의와 시험 결과가 없어 우리 기준으로 베끼지 않는다.  DEM 한계 · 소성: 말 없음.

> 2026-11-17 추가 — `vuquoc1999_elastoplastic_normal_contact_force_displacement_model` [VQZ99] (Vu-Quoc · Zhang, Proc. R. Soc. Lond. A 455, 4013–4044, 1999 · 단일 접촉 · ABAQUS 5.4 축대칭 탄성–완전소성 알루미늄 합금 구 (R 0.1 m · E 70 GPa · ν 0.3 · σ_Y 100 MPa) ↔ 마찰 없는 강체 평판 · P ≤ 1500 N (P/P_Y ≤ 41) · 다입자 · 압밀 · SE · NCM 0) — **'탄소성 접촉 DEM' 도 입자는 구 · 소성은 접촉 반지름과 곡률 보정 안에만 (접촉 법칙 층)**: a^ep = a^e (Hertz) + a^p · a^p = C_a⟨P − P_Y⟩ (식 2.3 · 2.5) · 곡률 R*_p = C_R R* · C_R = 1 + K_c⟨P − P_Y⟩ (식 3.3 · 3.6) · 2α = (a^ep)²/(C_R R*) (식 3.4) → 뉴턴으로 P (식 3.15) · 제하 = a^p · C_R 를 P_max 값에 고정한 Hertz (식 3.19–3.22) · 맞춘 상수 2 (C_a 2.33 × 10⁻⁷ m/N — 인쇄 단위 'N m⁻¹' 은 오기 · K_c 2.69 × 10⁻⁴ N⁻¹) = 같은 FEA 에서 뽑고 같은 FEA 로 비교 (표본 밖 검증 아님).
> · ★ Thornton (1997) 의 압력 캡 1.61σ_Y + 직선 소성 가지는 같은 변위에서 FEA 힘의 51–56 % (770.5 · 559.6 N ↔ 1500 · 1000 N · *"much too soft"* p.4034) · e 22–24 % 낮음 · 잔류 변위 35–47 % 큼 [카드 산술] — 결손 = 넓어진 접촉 (a²/Rα 1.3–1.4 · 곡률 평평해짐) × 높은 평균압 (FEA 1.9–2.3σ_Y [판독 그림 11] · 꼭대기 2.25 × 10⁸ N m⁻² [인쇄]) 이 거의 반반 [그 카드 §3-5] — 다접촉이 아니라 **단일 접촉에서 이미** 생기는 오차 (Varkey SI 의 'Thornton–Ning 단독은 FEM 보다 무르다' 와 같은 방향 · 재료 · 크기 다름).
> · 원문 DEM 쪽 한계 문장: 대시포트 = *"There is no solid basis for obtaining the coefficient of the dashpot"* · *"primitive NFD model for DEM simulations"* (p.4019) · Walton–Braun = *"e is not a material property"* (p.4017) · Thornton = *"there was no validation of the theory proposed in Thornton (1997) until now"* (각주 p.4019) · 상수 = *"One should not use these values for other examples without verifying their validity"* (p.4030) — 입자 형상 · 조밀 영역 · 접촉 독립 가정에 대한 말은 없다.
> · 우리 쪽 [카드 산술]: 이 FEA 의 겹침 ÷ 지름 ≤ 1.6 × 10⁻⁴ (a/R ≤ 0.015) ↔ 우리 SE ≈ 7.4–11 % (≈ 470–700 배 · α/α_Y ≈ 80 – 4 × 10³) — 법칙 · 상수를 우리 깊이에 옮길 근거 없음 · MPM 고유 (형상 소성 · 공극 메움) 에는 아무것도 주지 않는다 · 쓸 자리 = 단일 접촉 단위 시험 (U1 · U3 · U5) 의 해석 기준 (P–α 적재 + 제하 · 잔류 · e(v)) · 재구현 `tools/litdb/vuquoc1999_nfd_reproduce.py` (원문 인쇄값 15 개 재현) · Remark 4.2 *"it is not sufficient to use the coefficient of restitution to compare the accuracy of NFD models"* (p.4040) = 한 숫자 (e · 300 MPa 기공률 한 점) 맞춤 ≠ 법칙 검증.

> 2026-11-22 추가 — `kim2024_r2r_dry_10mah_nca_cathode_ptfe_two_step_calendering` [Kim24R2R] — **1 차 압연 압력이 AM 파쇄를 가른다 (정성 문턱 90–140 MPa · 이 막 · 이 이력)**: 1 차 140 MPa → SEM *"severe NCA fracture"* · BET 2.77 → 3.83 m²/g (+38 %) · 전해액 투과 466 → 560 s [판독 그림 4a · 4d] · 저자 해석 = 높은 1 차 압력에서 입자가 빈 곳으로 옮길 *"time available … is insufficient"* → *"NCA particles collided … severe fracture"* (p.7–8) · 파쇄 → 1 차 입자 노출 → 비표면적 ↑ ([47] = `trevisanello2021_sc_pc_ncm_cracking_diffusion`) · 처음 건식 10 mAh 전극 윗면 기공 막힘 = 파쇄 조각 + CB 응집 (S3 · p.2)
> · 우리 쪽: 조건 R7 의 정성 근거 — DEM Auerbach 판정 (후처리) · MPM AM 고정 강체는 파쇄를 못 낸다 · '같은 최종 밀도라도 낮게 먼저 누르는 이력이 파쇄를 줄인다' 를 R7 등록 칸 (누름 횟수 · 각 최대 압력) 으로 · 파쇄 지표 = 새 표면 (BET) 이라는 실험 꼴
> · ⛔ 파쇄 정량 · 크기별 · 결정 형태별 · 시료 수 없음 · SEM 한 장씩 · 액체 LIB · PTFE 2.2 wt% 막 (SE 없음) — 문턱 MPa 를 우리 침대로 옮기지 않는다.

> 2026-11-22 추가 — `tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode` [Tao23DM] (R. Tao · B. Steinhoff · … · J. Li, J. Power Sources 580 (2023) 233379 · 실험 · 계산 없음 · 액체 LIB 건식 PTFE NMC622 양극 92 : 3 : 5 · 고체전해질 없음) — **가압 전 혼합이 AM 2 차 입자를 깬다 (정성 사다리)**: 진동 볼밀 10 분 *"NMC secondary particles were mostly intact"* → 30 분 *"few NMC secondary particles are broken into primary particles"* → 60 분 *"more NMC secondary particles fracture into primary particles"* (p.3 · 그림 1) · 캘린더 윗면 = *"higher shear at the surface disassembling the NMC secondary particles"* → 조밀한 1 차 입자 층 (그림 S1) · 단면은 2 차 입자 더 온전
> · 우리 쪽: 조건 R7 의 정성 근거 하나 더 — 위 [Kim24R2R] (1 차 압연 압력 → 파쇄) 와 묶어 '공정 이력 (혼합 · 압연) → AM 파쇄' · 우리 초기 침대의 AM_P 크기 분포 = 원료 PSD (혼합 이력 없음) [카드 추론]
> · ⛔ 파쇄 비율 · 입도 · 결정 형태 · 혼합 에너지 · 온도 · 시료 수 없음 · SEM 시야 하나씩 · 그림 1e 저배율 칸은 배율이 1a · 1c 의 2 배 (축척 막대 127 vs 63 px [판독]) · 값 전이 금지.

> 2026-11-23 추가 — `sun2026_fff_printing_extruded_filament_sph_dry_electrode_preprint` [Sun26FFF] (ChemRxiv 2026 · 동료 심사 전 · 계산만) — **무른 상 = 연속체 (SPH 점성 유체 BC) · 단단한 상 = 이산 고체 구 (AM 반지름 5 µm)** 로 나눈 입자 모델 (LAMMPS RHEO · 쌍의 하나라도 유체면 유체 상호작용 · 고체 접촉과 결합은 따로 더함 · p.10) — 우리 MPM scaffold (SE 연속체 + AM 고정 강체) 와 같은 나눔인데 AM 이 움직인다.
> · 무른 상의 '고화' = 가정한 냉각 상태 θ (*"an assumed cooling rule rather than a temperature calculated from the energy conservation"* p.13) → 점도 최대 10 배 (η₀ 0.01 → 0.1 Pa s [카드 산술]) + BC–BC · BC–AM 결합 (k 2 pg µs⁻² = 2 mN/m [카드 산술] · 끊김 변형률 0.25 · *"not calibrated against electrical contact resistance or macroscopic mechanical strength"* p.15) · 압력 · 소성 · AM 모양 변화 없음 · 실험에 맞춘 값 0.
> · 우리 쪽: 후보 A (MPM 강체 AM + SE 한 속도장) 의 meshfree 판 선례로만 · ⛔ 300 MPa 압밀 · 하중 몫 · SE 소성 흐름에 쓸 숫자 없음.

> 2026-11-23 추가 — `cho2026_pore_network_homogeneity_powder_compacted_se_separator` [Cho26PN] — **FIB-SEM 단면 기반 2D 평면변형 · 선형 탄성 · 접합 계면 FEM (COMSOL 6.3 · Sn 리튬화 → 화학 변형 단방향) 의 분리막 응력 집중**: 공통 (BD + ND 모음) P90 넘는 von Mises 면적 BD ≈14.4 ↔ ND ≈4.8 % · 기공 경계 0–0.1 µm 칸 P95 ≈12.7 ↔ ≈7.7 GPa [판독] · 같은 D50 (1.584 µm) · 같은 기공 (6.752 %) GrainGeo 3D (복셀 0.2 µm · 20 MPa) 고응력 부피 몫 P90 ≈6.8 ↔ ≈13.7 % [판독] · 실험 = 100 사이클 뒤 BD 분리막 균열 · 음극 계면 박리 (유지율 63.1 ↔ 94.6 %).
> · 우리 쪽: MPM 응력장 후처리에 옮길 정의 = 공통 (pooled) P90 · P95 문턱 몫 · 기공 경계 거리 칸 (0–0.1 · 0.1–0.3 · 0.3–0.5 µm) 평균 · P95 · 인장 정수압 (σ_h > 0) 몫 · 후보 A′-0 (분리 가능한 접촉) 의 동기 — 이 모형은 모든 계면을 접합해 실험의 박리를 못 낸다 (원문 스스로 *"indicators of mechanically vulnerable regions rather than as direct predictions of fracture"* p.12) · U6 반례: GrainGeo 공극 봉우리 0.3 µm = 1.5 칸.
> · ⛔ 응력 크기 = 선형 탄성 · 접합 · 2D 의 값 (꼬리 ≈100 GPa 계급 [판독 그림 S20]) — SE 압입 경도 (440 MPa ≈2.2–2.7 GPa [판독]) 보다 크다 · 우리 MPM (σ_y 0.30 GPa) 이면 잘린다 → 상대 비교만 · 두 분리막에 같은 E (BD Er 33.13 GPa · 그림 1i 판독 ≈31.0 과 어긋남) · 소성 · 파괴 · 탈압 없음.

> 2026-11-23 추가 — `vanpeene2026_4d_nano_holotomography_dvc_graphite_silicon_chemomechanics` [Vanpeene26] (V. Vanpeene · O. Stamati · F. Cadiou · Q. Jacquet · J. Villanova · S. Lyonnard, Nature Nanotechnology (2026) · DOI 10.1038/s41565-026-02327-6 · 권 · 쪽 없음 · 실험만 · 액체 LIB 흑연–Si 음극 · Li 금속 반쪽 셀 · 고체전해질 · 압밀 없음 (적층압 ≈ 23 kPa 추정)) — **입자 단위 변형을 '측정' 으로 낸 화학기계 사례 (중단-operando 나노 홀로토모그래피 50 nm · 한 장 9 분 · 13 상태 + DVC)**: 국소 DVC (4 µm 창 · OCP 기준 total · 질량 중심 강체 운동 뺌 · Q8 → F → 극분해 · ε_V = det F − 1 · ε_D = ‖det(F)^(−1/3)U − I‖ · 식 7–8 · p.15–16) 로 전극 ε_zz 9.32 ≫ ε_yy 2.08 > ε_xx 0.98 % (5 mV) · ε_V 12.42 → 7.35 % · ε_D 7.23 → 5.38 % (74 % 남음) [원자료 MOESM11] · 이산 DVC (라벨 입자 56 개 · 입자 하나 = 창 하나 · 아핀 F) 로 입자 평균 ε_V 11.63 → 7.45 % · 깊이 띠 평균 3.96–6.17 % (0.065 V) · 입자 하나 5 mV 10.5–16.8 % [원자료 MOESM13] · 불확도 (충방전 없는 두 스캔) 국소 ε_V 0.36 · ε_D 0.53 % · 이산 ≈ 0.26 % (SI 주석 11).
> · 우리 쪽: MPM 장 후처리 (단계 6 언로딩 · 후보 A′) 를 같은 정의 (OCP · 첫 상태 기준 · 강체 뺌 · 창 평균 F · 식 7–8) 로 내면 측정 꼴과 바로 견준다 · Ⓑ DEM → MPM 입자 번호 승계 → 번호 무리마다 아핀 F = 이산 DVC 꼴 (R3 · R6) · 원문 해석 *"particle rearrangements and sliding within the binder matrix … particle–binder debonding"* (p.9–10) · *"dilatant shearing behavior, typical of dense granular and/or cohesive materials"* (SI p.42) · 이웃 흑연 > 10 → 비가역 ↓ (IF 0.71 · p.10) = 한 속도장 (붙음) MPM 이 못 내는 몫의 측정 쪽 근거 (A′ 동기 · 정성) · 흑연 = *"structural backbone"* (p.10 · R1 과 같은 방향).
> · ⛔ 하중 = 리튬화 팽창 (화학) · 압밀 · 기계 탈압 · SE 0 · 한 셀 · 한 사이클 · 본문 변형률 세 수 (ε_zz 8.8 · ε_xx 1.24 · ε_yy 2.43 %) 는 원자료의 최댓값 · 평균 · 끝값과 안 맞고 원자료 값도 그림 좌표 격자 (1/132 %) 위 — 값 전이 금지 · DEM · MPM · FEM 계산 0 (DEM 한계 진술 없음).

> 2026-11-25 추가 — `zhou2019_mpfem_2d_copper_powder_die_compaction_release` [Zhou19MPFEM] (Math. Probl. Eng. 2019, 5269302 · 2D MPFEM · MSC.Marc · Cu 원판 지름 1 mm · 판독 ≈200 개) — 층③ (입자 형상 변화) 의 **2D 원판 + 탈압 실례**: 원판마다 FE 메시 (요소 132 · 절점 169 = 면적 등가 지름당 ≈13 요소 [카드 산술]) · node-to-segment · 입자 간 Coulomb µ 0.2 · 강체 매끈 다이 · 위 펀치 변위 제어로 0 → 800 → 0 MPa.
> · 압축: 상대밀도 0.740 (P ≈ 0) → 0.907 (300 MPa) → 0.984 (723 MPa) [판독 — PDF 벡터 표식] · ρ ≈ 0.95 위 'bulk' 단계 [인쇄] · 원판 → 다각형 (Fig. 4e).  상대밀도 = 2D 면적 분율 (Fig. 4 패널 높이비 ↔ 그림 2 밀도비 0.8 % 안 [판독 + 카드 산술]) = 우리 Φ_m 과 같은 꼴.
> · 탈압: 입자 평균 von Mises 361–379 → 257–273 MPa (정점의 68–73 % 가 남는다) · 공극 둘레 31 절점 평균 333 → 188 MPa (절점별 −3 … −76 %) · 높이 +1.5 % (0 MPa) → +3.8 % (아래쪽 균열 열림) [판독] · 결합재 없음 → 아래쪽 균열 [인쇄].  높이 회복 1.5 % = 재료 1 축 탄성 (평면변형 가정 0.42 %) 의 ≈3.6 배 [카드 산술] — `pycompact2025_dem_mpfem_workflow` 3D (≈8 배 · §15.5) 와 같은 방향 = 접촉 열림이 주역.
> · 우리 쪽: [DEM 우선 (수영)] 2D 49 원판 S/F 벤치마크 (Q13 · `docs/reviews/suyoung_q13_return_20261125/README.md` · 가지 `codex/suyoung-q13-return-1125`) 의 FE 팔 설정 선례 · 탈압 (R4) 관측량 넷 (높이 · 입자 평균 응력 · 공극 둘레 응력 · 균열) 의 꼴.  ★ S (한 속도장) 는 원리상 떨어지지 못한다 → 탈압 뒤 높이 · 균열은 압축 압력이 못 가른 S/F 를 가를 첫 관측량 후보 [추정 · 검증 전].
> · ⛔ 메시 수렴 시험 없음 (지름당 ≈13 요소 = 우리 MPM 12 칸 자리 · 우리는 거기서 같은 변위 12↔24 칸 압력 차 S 18.24 % · F 19.25 %) · 평면변형/응력 · 정적/동적 · 펀치 속도 · 입자 수 · 다이 폭 미기재 · 2D 모의 ↔ 3D Cu 실험의 'excellent consistency' 는 과장 (초기 ρ 0.740 ↔ 0.550 · 100 MPa 에서 +0.13 [판독]) · 본문 'completely released' ↔ 그림 8b · 11 불일치 · Cu (E/σ_y0 ≈1,190 [카드 산술 · 해석 가정] · 경화 m 0.237) ↔ 우리 벤치마크 E/σ_y 25 · 경화 0 → 절대값 전이 0 건.

> 2026-11-25 추가 — `huang2017_mpfem_2d_binary_al_sic_hard_soft_compaction` [Huang17AlSiC] (Powder Technol. 314, 39–48, 2017 · 2D MPFEM · MSC.Marc · segment-to-segment · 입자당 요소 1200 = 면적 등가 지름당 ≈39 요소 [카드 산술] · 국부 적응 + 전체 다시 메시 · 완전 Newton–Raphson) — 층③ 의 **단단한 + 무른 이원 FE 실례**: 무른 Al (E 62.59 GPa · K 225.9 MPa · n 0.05) + 단단한 SiC (E 470 GPa · 탄성 변형체) · 정렬 SC · HCP ↔ DEM 무작위 (판독 96–98 원판 · R_Al/R_SiC 1.5 · 2 · 3 · SiC 10–50 %).
> · 기전: 무작위에서 힘 사슬 = **맞닿은 SiC 사슬** · 큰 응력이 SiC 에 (987.69 MPa 에서 > 1000 MPa [판독]) · 무른 Al 이 공극을 채우고 끝에 SiC 가 둘러싼 닫힌 공극 [인쇄].  SiC ↑ → Heckel 기울기 M ↓ (≈0.0055 → 0.0035 MPa⁻¹ · SiC 10 → 50 % [판독 + 카드 산술 · 원문에 값 없음]).
> · 정렬 충전: 미끄럼 없음 · 배위수 일정 (HCP CN_Al 12 · CN_SiC 3 · SC 8 · 4) · Al = 정다각형 · 입자 간 µ 0 ↔ 0.2 곡선이 거의 같다 (그림 3) ↔ 무작위에서는 µ 가 초 · 중반 압력을 10–15 % 옮긴다 (그림 4 [판독]).
> · 우리 쪽: (나) 단단–단단 접촉이 하중을 진다 = MPM DO-NOT ② (얼린 AM 하중 0 · `fam_platen_prereg_20260812.md` §11) 의 반대 극을 FE 로 · DEM AM 차폐 (순수 SE overlap 11–12 % ↔ 복합 1.75 % · CLAUDE.md E_SE 절) 와 같은 방향.  (가) 7 × 7 정사각 배열의 Q13 'S/F 구별 못 함' 은 미끄럼이 대칭으로 막힌 몫일 수 있다 [추정 · 검증 전].
> · ⛔ 크기 역할 반대 (단단 = 작고 소수 ↔ 우리 단단 = 크고 다수 · 지름 12 : 4 : 1) · SiC 파괴 없음 · 탈압 없음 · 실험 없음 · 메시 수렴 없음 · 표 2 '입자 간 µ 0' ↔ 본문 '입자–다이 µ 0' 어긋남 (그림 5–11 의 µ 미상) · 그림 7 ρ₀ 0.7541 (캡션) ↔ 0.7451 (본문) · 절대값 전이 0 건.

> 2026-11-25 추가 — `li2022_mpfem_3d_soft_hard_composite_compaction_vibration_unloading` [Li22MPFEM3D] (Math. Probl. Eng. 2022, 8580849 · 3D MPFEM · MSC.Marc · 구마다 요소 1014 = 부피 등가 지름당 ≈12.5 [카드 산술] · node-to-segment · 아크탄젠트 정칙화 Coulomb µ 0.2 · 강체 매끈 원통 다이) — 층③ 의 **3D 무름 + 단단 실례 + 탈압**: 같은 크기 (1 mm) 의 무름 (E 62.59 GPa · C 225.9 MPa · n 0.25) + 단단 (E 120 · C 575.3 · n 0.237 — 둘 다 소성 금속 · 이름 없음) · X_soft 25 wt% · ≈50 구 [판독 · 자릿수 · 원문 없음] · 자연 ↔ 진동 DEM 충전 · 압축 ≈200 MPa → 유지 → 탈압.
> · 압축: 상대밀도 ≈0.47–0.50 → ≈0.83–0.84 (≈200 MPa · 모의 · 실험 모두 [판독 — PDF 벡터]) · 진동 효과는 초반만 (실험 25 MPa 에서 +0.035 · ≈120 MPa 위 같음) · 아래가 위보다 덜 조밀 [인쇄].
> · 기전: 응력은 단단한 구에 · 무른 구는 단단한 구에 눌린 자리가 **안으로 오목** → 이웃 공극으로 못 들어가 공극 채움을 막는다 · 무른 구가 단단한 구를 감싼다 [인쇄].  탈압: 입자 가운데 응력 단단 ≈230 → ≈88 · 무름 ≈180 → ≈40 MPa (본문 '거의 0' 과 다름) · 표면 최대 절점은 −2 … −9 % 만 (벽 근처 무름 −44 %) [판독 + 카드 산술].
> · 우리 쪽: (나) AM 이 SE 를 누르는 자리의 '오목 → 공극 채움 막힘' 꼴을 scaffold MPM SE 단면에서 찾을 것 [추정] · 탈압 팔에 입자 안 단면 (가운데 · 세 축) 판독 · 3D MPFEM 검산 상자의 규모 (≈50 구 자릿수) 근거.
> · ⛔ '단단' = 소성 금속 · 같은 크기 (우리 AM = 거의 항복 안 함 · 깨짐 · 4–12 배 큼) · 실험 소재 · 조건 미기재 · 소재 이름 · 밀도 없음 · 탈압 뒤 밀도 없음 · 메시 수렴 없음 · 참고문헌 번호 한 칸 어긋남 ([40] 이 Wu 가 아니라 Güner) · 절대값 전이 0 건.

> 2026-12-24 추가 — `audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface` [Audry24MPFEM] (N. Audry · B. Harthong · D. Imbault, *J. Mech. Phys. Solids* 192, 105807 (2024) · DOI 10.1016/j.jmps.2024.105807 · 3D MPFEM · ABAQUS 명시 동역학 · 납 물성의 구 346 개 · 부착 접촉 · 탈압 뒤 여러 방향으로 다시 걺 · 실험 0) — **압분체의 강도는 누른 밀도와 부착 에너지 γ 가 정한다 · 부피당 접촉 면적 Γ 는 강도 식이 아니라 접촉이 더 줄어도 응력이 오르지 않는 곳 (한계 응력) 을 찾는 지표다 · 제작 응력을 접촉에 남기는 식은 따로 있다: α = σ_max/(3σ₀ + σ_max) (식 4 · 떨어지면 0).**
> · 원문 [Fig. 7 · 8b 판독 · 본문에 인쇄된 강도 없음 · γ 10 J/m²]: 누른 축 방향 일축 인장 다이 0.73 → 5.05 MPa (상대밀도 0.67 → 0.89) · 등방 0.76 → 6.54 MPa (0.70 → 0.95) = 누른 응력 (등방은 평균 · 다이는 축) 의 0.23–0.36 배 [카드 산술].  같은 밀도에서 다이가 등방보다 인장 ≈1.3 배 · 압축 항복 1.34–1.46 배.
> · 부착이 드러나는 시험 [Fig. 3 · 8b 판독 · 등방 0.91]: γ 1 ↔ 10 에서 누른 끝 응력 13.71 ↔ 13.87 MPa (1 %) · 일축 압축 ≈1.4 ↔ 5.7 · 일축 인장 ≈0.3 ↔ 4.3 · 등방 인장 0.44 ↔ 6.45 MPa — 같은 Γ (≈33.6 mm⁻¹) 에서 갈린다.
> · 탈압 [Fig. 3 · 4a · 카드 산술]: 평균 응력 0 까지 빼면 Γ −1.3 % (γ 10) · −2.4 % (γ 1) · 부피 +0.26 % (빼기 끝점에서 다시 거는 길로 읽음).  부착이 없으면 접촉 면적이 0 까지 준다 (p.9 [본문]).  변위로 빼서 끝점이 평균 응력 −4.3 MPa 로 인장 쪽이다 (본문은 *"close to zero"*).
> · 우리 쪽 [재료가 달라 판정 안 함]: 탈압 때 접촉이 주는 몫은 납 1.3–2.4 % ↔ 우리 DEM 겹침 20 % 회복 (이력 비 5 로 정해진 값) 이라 맞추지 않는다 — E/항복 이 납 2000 ↔ 우리 MPM 5.1 (1.53 ÷ 0.30 GPa).  MPM 은 SE 한 속도장이라 SE 끼리 떨어지지 않아 이 논문의 한계면 (접촉 분리) 이 나올 수 없다 [카드 해석] · 이 문서에 우리 압분체 강도 값은 없다.  무차원 부착 W/(σ_y d) 는 이 논문 γ 1 · 10 이 0.0014–0.0029 · 0.014–0.029 (처음 항복 · α 1 기준 · 입경은 Γ 에서 되짚은 ≈70–140 µm · γα 와 경화한 항복으로 셈하면 6 분의 1) ↔ LPSCl (0.30 GPa · 1–3 µm) 이 원자 쌍정 입계 W 로 0.0001–0.0019 · 펠릿 G_c 로 0.006–0.021 [카드 산술 · 에너지 부류가 다르다 → §I-3 · §I-38].  이 문서의 W_ad 1.107 J/m² 는 SE‖양극 활물질 쪽 계산값이고 (`comparison_vs_ours.md` 의 [Wang22Res] 접합일 줄), γ_SE 1.211 J/m² 는 비정질 표면 계산이라 (같은 문서의 [Pust25] 줄) 둘 다 SE–SE 접촉의 γ 자리에 넣지 않는다.
> · 쓸 것 ★: D0 · A′ 의 결합 세기 = W × α(접촉이 겪은 최대 법선 응력) · 떨어지면 0 → 접촉마다 기억할 값은 하나다.  ⚠ 저자는 낮은 밀도의 부착에는 이 식만으로 모자랐다고 읽는다 (p.10) — 실제 분말은 법선 응력이 작으면 부착이 아예 없을 수 있다는데 (p.11) 식에는 그런 문턱이 없다 [카드 해석].  300 → 600 MPa 에서 α 의 증가는 p₀ 를 3 × 0.30 GPa 로 두면 1.6 배, Heckel P_y 138 MPa 로 두면 1.2 배 [카드 산술] 라 p₀ 의 뜻을 먼저 정한다.  단계 3 · 6 대조 항목 (순서만): 부착을 10 배 바꾸면 누른 끝 응력 ≪ 일축 압축 < 일축 인장 순으로 벌어진다 — 누르는 힘으로는 법선 부착의 세기를 가리지 못한다 (등방 0.91 한 점 · 마찰 0.1 고정이라 미끄럼을 막았을 때의 차이는 이 자료로 모른다).
> · ⛔ 절대값 전이 0 건 (납 · γ 가정값) · γ 1–10 J/m² 는 두 면을 함께 떼는 일이고 인용 없는 가정 범위다 (측정 · DFT 와 같은 줄 금지) · 밀도별 강도는 γ 10 하나 · Γ 로 강도를 셈하지 않는다 · 누른 축에 수직인 인장 (지름 압축 시험의 방향) 없음 · 인쇄된 상대밀도 식 ρ = V/V₀ 는 숫자와 안 맞는다 (0.91 ↔ 0.60) · 입경 · 되풀이 미기재.

> 2026-12-27 추가 — `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` [Martin03] (C. L. Martin, *Acta Mater.* 51, 4589–4602 (2003) · DOI 10.1016/S1359-6454(03)00296-9 · 3D DEM · 완전 소성 구 4000 개 · 주기 경계 · 회전 없음 · 누르기 → 탈압 → 등방 인장 · 실험은 인용 비교만) — **부피 되돌아옴은 p0/E\* (접촉 압력 3Σ ÷ 환산 영률) 에 비례하고 누른 밀도와 함께 는다 (식 19) · 접촉 손실과 뺀 뒤 강도는 부착 ÷ 탄성 에너지의 비 χ 와 누른 밀도가 정한다 · 되돌아옴의 크기를 실험과 견준 자료는 없다.**
> · 원문 [Fig. 4 · 5 판독 · p0/E\* 0.018 인 금속 꼴 · 등방]: 상대밀도 누른 채 (그림의 꼭대기) → 거시 압력 0 = 0.701 → 0.690 · 0.8005 → 0.780 · 0.9005 → 0.872 · 0.950 → 0.917 = 부피 1.6 · 2.5 · 3.2 · 3.5 % (본문은 정수로 2 → 4 %).  닫힌 다이 뒤 축 ÷ 옆은 축을 먼저 빼면 7.0 → 2.4, 세 방향을 함께 빼면 2.9 → 2.2 (0.70 → 0.95 · Fig. 10 [판독]) · 부피는 등방과 거의 같다 [본문].
> · 접촉 [Fig. 6 · 7 판독 · 카드 산술 · 0.70 → 0.95]: 잃은 접촉 48–63 % (χ ≈10⁻⁵) · 30–44 % (≈10⁻³) · 8–18 % (≈5·10⁻²) · 남은 접촉의 반지름은 누른 끝의 0.09–0.14 배 (≈10⁻⁵) · 0.66–0.79 배 (≈5·10⁻²).  등방 인장 강도 = p0 의 10⁻⁶–10⁻² 배 (Fig. 8).
> · 우리 쪽 [카드 산술 · 판정 안 함]: p0/E\* 는 이 논문 0.018 ↔ LPSCl 0.068 (영률 24 GPa · 항복은 잰 값이 아니라 우리 MPM 입력 0.30 GPa · 경도 0.55–1.87 GPa 를 p0 로 놓으면 0.042–0.14) ↔ 우리 DEM (E 1.35 GPa) 0.19–1.2 · MPM 0.89 → 우리 두 모델은 완전 소성 전제 밖이라 식 19 를 대지 않는다.  LPSCl 은 전제의 경계에서 등방 부피 ≈12 % (누른 채 0.88 · 경도로 놓으면 7–25 %) 이고, [Miss26] 의 밀도 (누른 채 0.93–0.96) 와 다이의 축 몫으로 셈하면 축 ≈7–8 % (경도로 놓으면 4–16 %) 다 ↔ [Miss26] (Li₅.₅PS₄.₅Cl₁.₅) 두께 다이 안 1.6 · 2.8 % (300 · 400 MPa) · 다이 밖 6.5 %.  우리 DEM 은 이력 비 5 라 겹침의 20 % 가 돌아온다 → ⟨δ⟩ = 지름의 11–12 % 에서 부피 ≈7–8 % 이고 영률과 무관하다 ([Walton93] 줄의 "덱 이력 비가 정한다" 와 같은 말).
> · 쓸 것 ★: U3 의 해석해 = 빼기 처음 기울기 2E\*a0 · 다 뺐을 때 되돌아온 깊이 2p0a0/E\* · 떼는 힘 1.5πw(E\*a0/p0) [카드 산술] — 완전 소성 (E/σ_y ≳50(1 − ν²)/(a/R) · a/R 0.5 면 ≈90, 0.3 이면 ≈150) 에서만 정답이고 (이 깊이는 큰 변형 쪽 끝 a/R ≈0.16 을 넘어 접촉 압력이 3Σ 아래로 줄 수 있으므로 p0 · a0 에는 잰 값을 넣는다), 떼는 힘이 영률을 따라 주는 것도 그 범위 안이다 (탄성 접촉이면 영률과 무관) · 중간 점 표는 카드 §4-H.  단계 6 대조 항목 후보: 누른 밀도를 고정하고 영률만 2 배 → 되돌아옴이 반이면 재료가, 그대로면 이력 비가 정한 것, 그 사이면 판정하지 않는다 · 접촉 손실은 개수와 반지름을 따로 적는다 · 봉우리 압력의 10 % 에서 남은 되돌아옴의 몫 (이 논문의 부착이 약한 기준 재료 22–24 % · 접촉 하나의 식으로는 χ 0.003–0.046 에서 ≈20 → 16 % [카드 산술] · 붙은 채 직선이면 10 %) 으로 접촉이 떨어질 수 있는지를 본다 (처음 기울기 ÷ 고체 K 0.17–0.20 은 붙은 목과 같아 못 가른다).
> · ⛔ 절대값 전이 0 건 (이름 없는 금속 꼴 · 단일 크기 구) · 저자가 상대밀도 0.85–0.90 위는 *"with some care"* 라 적었다 (접촉끼리 부딪힘 · 섞은 계는 더 낮은 밀도부터 · p.4601–4602) · 철 분말 인장 강도와는 자릿수만 맞고 0.73 → 0.92 에서 커진 폭이 실험 ≈11 ↔ 계산 ≈1.7 배 [판독] · 단단한 입자 결과는 크기비 1 · 고체의 40 % 까지라 우리 복합에 방향도 옮기지 않는다 · 벽 · 경화 없음 · 점마다의 재료와 되풀이 미기재.

> 2026-12-27 추가 — `martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem` [Martin04] (C. L. Martin, *J. Mech. Phys. Solids* 52, 1691–1717 (2004) · DOI 10.1016/j.jmps.2004.03.004 · [Martin03] 과 같은 접촉식의 3D DEM (완전 소성 구 4000 개 · 벽 · 회전 · 전단으로 떨어짐 없음) + 평균장 식 · 실험은 문헌 금속 가루) — **[Martin03] 에 보태는 것 = 빼기를 시작하는 순간의 강성 · 다이로 누른 뒤의 축 인장 강도 · 떨어진 접촉이 다시 닿는 규칙 (가정) · 항복면.  되돌아옴의 크기는 다루지 않는다 (p.1693).**
> · 강성 [Fig. 3 판독 ±0.003 · 누른 채에서 막 빼기 시작한 한 점 · 옆을 묶고 축만 풀어 등방 Hooke 로 바꾼 값]: 압밀체 영률 E ÷ 입자 고체 영률 E0 = 0.18 · 0.29 · 0.38 · 0.40 (다이) · 0.11 · 0.20 · 0.29 · 0.32 (등방 · 누른 채 상대밀도 0.70 · 0.80 · 0.90 · 0.95).  입자의 항복과 무관하다 (p.1701).  더 빼면 크게 줄 것이라고 저자가 내다봤지만 그 자료는 없다 (p.1715).  다이에서 잰 구리 · 스테인리스 · 철 가루 (처음 밀도가 0.64 보다 낮음 · p.1702) 는 이 DEM 의 0.5–1.4 배 (0.70–0.90) · 1.15–1.7 배 (0.91–0.955) 다 [카드 산술].
> · 강도: 등방 인장 = 누른 압력 × χ̄^1.2 (χ̄ = 접촉의 부착 ÷ 탄성 에너지의 평균 · 식 40 · 같은 밀도끼리의 지수는 χ̄ ≥4·10⁻⁴ 에서 1.1 [카드 산술]) 이지만 [Martin03] 의 강도와 같은 자료로 읽혀 새 검증이 아니다.  당기는 방식을 실험에 맞춘 축 인장에서 철 가루의 크기는 DEM 의 0.23–1.4 배로 자릿수가 맞지만 (저자 *"broad agreement"*), 밀도 0.73 → ≈0.9 에서 커진 폭은 실험 ≈10 배 ↔ DEM ≈1.7 배다 [판독 · 밀도는 χ̄ 에서 되짚음 · 부착 에너지 1 J/m² 는 저자의 가정 · 밀도와 무관한 다른 한 값으로 바꿔도 기울기는 그대로].
> · 우리 값과 견준 줄 [카드 산술 · 판정 안 함 · 두 값은 상태와 정의가 다르다]: 상대밀도 0.87–0.90 의 다이 비 0.36–0.38 × LPSCl 22–24 GPa (연화 안 한 값 · 완전 소성 전제의 경계) = 누른 채 빼기를 시작할 때 ≈8–9 GPa ↔ 다 뺀 Li₆PS₅Cl 펠릿 굽힘 4.7 ± 1.1 GPa (`song2025_porous_…` · 360 MPa 로 누르고 60 °C 2 h · 기공 13 %).  우리 DEM 에서 넣은 영률은 누른 겹침을 정하고, 그 압력 · 겹침에서 빼는 기울기는 이력 비 (SE–SE 5) 가 정하므로 "18 배 연화 = 빼기 강성이 실물의 18 분의 1" 로 읽지 않는다 (같은 모델에서 영률만 바꾸면 겹침을 거쳐 빼기 강성도 바뀐다) [카드 해석 · 방향만 · 크기는 단계 6 의 덤프로 잰다].
> · 쓸 것 [제안 · U1 → U3 → 단계 6]: 누른 접촉을 조금 빼 기울기를 2E\*a0 (E\* = 그 모델에 넣은 환산 영률 · a0 = 잰 접촉 반지름) 와 견주고, 떼었다가 다시 누르면 어느 중심 거리에서 닿는지 적고 a0 에서 소성으로 이어지는지 본다 (Fig. 2 · 떨어질 때의 거리에서 닿는다는 것은 저자의 가정이고, 다른 가정으로도 거시 응력에 뚜렷한 차가 없었다고 적음 · p.1695–1696).  이력 스프링은 2E\*a0 를 따르지 않으니 k₂ 를 따로 적는다.  단계 6 은 끝까지 빼기 전에 축 응력의 20–30 % 만 빼고 (Fig. 5 는 상대밀도 0.80–0.95 에서 20–28 %, 0.70 · 0.75 에서 38 · 33 % · 변형 ≈0.3 % [판독] · 저자의 강성은 빼기 시작의 기울기 · 우리 계의 변형 폭은 다시 정하고 두 폭에서 기울기가 같은지 본다) 다시 눌러 E · 푸아송비 · 봉우리로 돌아오는 정도 (이 논문의 다이는 7–9 % 낮음) 를 먼저 적는다.  E ÷ (그 모델에 넣은 영률) 이 1 을 넘으면 이력 비가 정한 강성으로 읽는다 [카드 해석].
> · ⛔ 식과 E/E0 를 우리 두 모델에 대지 않는다 (완전 소성 전제 밖 · [Martin03] 줄) · ⛔ 다 뺀 펠릿의 영률로 인용하지 않는다 · ⛔ "구리 · 알루미늄에서 입경 효과가 확인됨" 으로 옮기지 않는다 (구리 23 ↔ 14 µm 는 크기비 1.64 인데 χ̄ 가 17 배 달라 크기만의 효과를 못 가르고, 14 µm 는 열 점이 모두 모형 범위 χ̄ < 0.1 밖 · 강도를 χ̄ 에 댄 지수는 맨 위 점끼리 1.13, 맨 아래 점끼리 0.47 이고 점의 밀도를 몰라 DEM 과 맞는다고도 어긋난다고도 세지 않음 [카드 산술] · 알루미늄 19 ↔ 3 µm 는 받치되 3 µm 쪽은 모두 모형 범위 χ̄ < 0.1 밖) · ⛔ Fig. 3 의 "Eq. (27)" 실선은 인쇄된 식보다 4–18 % 낮다 (0.70 → 0.95 · 새 접촉 항을 뺀 값과 맞음) · 접촉끼리 부딪힘은 0.85 부터일 수 있다고 저자가 적음 (p.1715).

> 2026-12-27 추가 — `gonzalez2019_loading_unloading_contact_law_bonding_strength_die_compaction` [Gonz19] (M. Gonzalez, *J. Mech. Phys. Solids* 122, 633–656 (2019) · DOI 10.1016/j.jmps.2018.09.023 · 접촉식 + 3D 정적 입자 계산 · 같은 크기 구 6512 개 · 마찰 0 · 단단한 다이 · 실험과 겹친 그림 없음 · 보충 자료 못 받음) — **DEM 탈압 접촉식 후보 (C′): 접촉마다 a_P (소성으로 눌린 가장 큰 반지름) · a_B (붙은 반지름) 두 수만 기억하고, 결합이 있어도 뺄 때 처음의 힘이 끊기지 않는다 (식 3–5 · 13).  접촉 하나의 시험 (U1 · U3) 부터 쓴다** [카드 해석].  누름식은 상대밀도 0.8–0.85 가 어림 한계다 ([Harthong09] · 원문은 큰 변형의 구속 의존이 *"not captured"* 라고만 적음 · p.636) → 우리 밀도 (순수 SE 0.87–0.90) 에는 접촉 간섭 항이 더 필요하다.  제하식은 유한요소와 겹침 1.1 % (÷ 지름) 까지만 견줬는데 압밀체의 평균 겹침은 7–12 % 다 (누른 채 0.73–0.995 · [카드 산술]).
> · 입력 = E · ν · κ · m (굳음 σ = κε^{1/m}) · K_Ic (결합의 파괴 인성) + 수치값 ξ_B (뜀을 메우는 정칙화 · 0.01).  떼는 힘 · 반지름의 오차는 결합 ÷ 탄성 에너지 비 χ (이 논문의 정의 · [Martin03] 의 χ 보다 1.85 배 큼) 가 0.03–0.17 이면 1 % 안, 1.4 까지 5 % 안 [Fig. 5 · 6 · 식 4 로 카드 산술].  다른 물질의 짝은 m 이 같거나 한쪽이 강체일 때만.  시간 간격 · 접선 힘 · 감쇠는 없다 (정적 풀이).
> · 압밀체 [판독 · 이름 없는 두 재료 · E/κ 는 둘 다 33]: 다이 안에서 위 펀치만 뗀 축 되돌아옴 (누른 높이 기준) 1.2 → 3.5 % · 1.2 → 4.4 % (누른 채 상대밀도 0.67 → 0.995 · 끝 = 펀치가 떨어진 점).  이 가운데 20–40 % 는 봉우리 압력의 1 % 아래 꼬리에서 생긴다 (1 % 까지만 세면 0.995 에서 2.6 · 3.1 %) → 남긴 압력을 맞춘 뒤 견준다.  무른 재료를 0.995 까지 눌렀다 빼면 닿은 접촉 수 −1.3 % ↔ 결합이 살아 있는 접촉 수 −8 % (Fig. 16 의 합 · 끊긴 결합만 빠졌다고 읽음 [카드 해석]) ↔ 결합 넓이 −5.9 % 다 (남은 접촉의 반지름이 준 몫은 셋 다 안 들어감).  ⚠ 평균 접촉의 결합 ÷ 탄성 에너지 비가 [Martin03] 이 옮긴 제하 이론의 좋은 근사 범위 (< 0.1 · 2 차 인용) 보다 5–12 배 크다 [카드 산술] → 크기는 옮기지 않는다.
> · 우리 값과 견준 줄 [카드 산술 · 판정 안 함]: 이 식에서 접촉 하나의 회복은 κ/E 에 비례하고 깊을수록 준다 (이 재료에서 겹침이 지름의 5 → 20 % 일 때 눌림의 26 → 19 %) ↔ 우리 DEM 은 이력 비 5 (SE–SE) 라 깊이 · 영률과 무관하게 20 % 다.  크기가 비슷한 것은 우연으로 본다 [카드 해석].  κ 를 그대로 두고 영률만 18 배 연화 (24 → 1.35 GPa) 하면 회복이 18 배가 되므로 **이 제하식은 연화 영률과 함께 쓰지 않는다** — 쓰려면 누름을 κ · m 이 맡고 영률은 24 GPa 로 되돌린다.
> · 쓸 것 (U1 → U3 → 단계 6): 제하 깊이의 계수부터 고른다 — 이 식은 2.36 p_m a_P/Ē (p_m 접촉 평균 압력 · Ē 환산 영률), [Martin03] 은 2.0 이고, 결합 없는 유한요소의 남은 겹침 셋 (R 2 mm · 겹침 ÷ 지름 0.20–0.61 % 에서 뺌) 은 뒤쪽에 가깝고 결합 있는 한 벌은 그 사이다 [Fig. 3 · 7 판독 · 카드 §4-H].  결합 값은 어느 부류 (원자 입계 · 펠릿 · 소결) 의 것인지 결과 전에 적는다.
> · ⛔ "되돌아옴이 E/κ 로 정해짐을 압밀체로 보였다" 로 인용하지 않는다 (두 재료의 E/κ 가 같다) · ⛔ "0.995 까지 검증된 접촉식" 아님 · ⛔ 처음 제하 기울기를 강성으로 옮기지 않는다 (첫 단계에 압력이 15–25 % 떨어진다 · 까닭은 원문에 없음) · ⛔ 큰 변형 그림 (Fig. 3d) 의 식 ÷ 유한요소 배수는 옮기지 않는다 (유한요소 점은 20.5 MPa · 식의 선은 15.5 MPa 로 나뉜 것으로 읽힘 [카드 해석]) · 식 7 의 χ 는 √χ 의 오식 · Fig. 15 의 밀어내는 압력은 식 20 의 1/4 [카드 산술].

> 2026-11-25 추가 — `singer2022_partitioned_mpm_dem_coupling_kratos` [Singer22] (Adv. Model. Simul. Eng. Sci. 9:16, 2022 · KRATOS · MPM 암시 Newmark + 경계 입자 점하중 ↔ DEM Hertz–Mindlin 스프링–감쇠 + 벽 조건 · Dirichlet–Neumann · 보존 사상 Hᵀ · Gauss–Seidel 약결합 · 같은 Δt) — **강체 (DEM) + 연속체 (MPM) 결합의 공개 선례** · 검증 = 2D/3D 빔 + 구 충격 (해석해 · DEM–FEM 대조) · 2D 모래 흐름 (Mohr–Coulomb · E 50 kPa) 이 나무 블록 (DEM 구 8 × 8 다발) 을 넘김 (멈춘 자리 34.5 ↔ 34.6 cm · 39.7 ↔ 40.1 cm [인쇄]).
> · ★ 큰 DEM 구 하나 = 합력 하나 → 격자 몇 노드에만 실려 연속체가 구로 스민다 (그림 5) → 구 다발로 푼다 [인쇄].  우리 AM_P 지름 ≈85 칸 (real_14 · 384 격자 dx ≈141 nm · CLAUDE.md 격자 판정) 이면 같은 함정 [카드 산술 · 추정].
> · 우리 쪽: 메모 3.2 후보 A (강체 AM + SE 한 속도장) 와 **물리 짝은 같고 결합 위치가 다르다** — 이 논문은 MPM 외곽의 경계 입자 ↔ DEM 벽 (분할) · 후보 A 는 격자 노드에서 강체가 힘 · 토크를 받음 (단일 · `hu2018_mls_mpm_cpic_two_way_rigid_coupling` 꼴).
> · ⛔ 분말 압축 · 고압 준정적 · 조밀 다입자 선례 0 · 수렴 시험 없음 · 약결합 안정은 경계 입자를 몸 안쪽 δ 로 옮겨 땜질 · 둘째 블록 회전각 평균 절대 오차 6.3° 로 Jiang 외 (5.0°) 보다 크다 [판독 + 카드 산술] · 빔 예제 속도 본문 −0.01 cm/s ↔ 그림 1 cm/s.

> 2026-12-18 추가 — `quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse` [Quach25MxD] (EPJ Web Conf. 340, 09021, 2025 · Powders & Grains 2025 · 학회 4 쪽 · 2D 명시 MPM (MUSL · FLIP–PIC · 3 차 B-spline) 물질점마다 3D 3 주기 DEM 셀 (강체 구 · 점성 감쇠 마찰 접촉 + 탄성-취성 결합) · Love–Weber + 운동 응력 · CHCL) — **계층 (FE²-꼴) MPM×DEM 의 공개 선례 · 두 척도 모두 관성** · 예제 = 응집 '눈 같은' 기둥 붕괴 하나 (높이 2.4 m · d 370 µm · 550 kg/m³ [인쇄]) · 정성 대조만.
> · ★ 셀이 큰 전단으로 일그러져 최소 치수 ≈ 입경이 되면 CHCL 이 대표성을 잃어 계산을 멈췄다 (p.3 [인쇄]) — '계층 균질화가 어디서 깨지나' 의 문헌 문장 · 걸음 맞춤 Δt^MPM = Σδt · Δt^MPM = Q_h d_min/|ḣ_p|_sup · 요동 응력은 마지막 Q_σΔt^MPM 회귀 끝값 (Q 값 · 계수 · 격자 · 셀 입자 수 전부 [미확인]).
> · 우리 쪽: 이 논문 MPM = 거시 연속체 (구성식 = DEM 셀) · 우리 MPM = 입자 해상 — 역할이 반대 · DEM↔연속체 세 꼴 (분할 [Singer22] · 한 번 인계 (우리 scaffold · PyCompact) · 계층 [Quach25MxD]) 의 셋째 · 우리 계 (AM 4–12 배 큰 입자 · 펠릿 두께 ≈ 입경 수십 배) 는 척도 분리가 약해 계층 꼴의 근거로 쓰지 않는다 [카드 추론].
> · ⛔ 압축 · 탈압 · 준정적 0 · 값 전이 0 · 수렴 · 정량 검증 0 (결론 'validated' 는 정성) · 식 (3) 인쇄 꼴 δt = Q_t π √(k_n/m_min) 차원 틀림 (√(m/k) 로 읽어야 [카드 산술]) · 2D 거시 ↔ 3D 셀 면 밖 처리 미기재.

## D. 패킹 / Furnas dip — DEM·기하 소유, 소성 MPM 불가
> ★ **할라이드 cross-check (Varkey ↔ Kim 2025):** Varkey 2026 (할라이드 Li₃YBrCl₆) = 할라이드 *압밀/σ* (E=10.58 →
> stiffer → floor 21/37 %); **Kim 2025 (할라이드 Li₂ZrCl₆ LZC) = 할라이드 *계면 kinetics*** (bulk σ 0.51 < LPSCl
> 1.6, BUT R_ct 가 LPSCl 보다 *낮음* = 산화안정성↑). ⇒ **할라이드 = "안정하나 σ 낮음"** 의 두 측면(압밀 Varkey /
> kinetics Kim). 우리가 할라이드로 확장 시 E·σ·R_ct 셋 다 재보정 필요.
- 문헌: Varkey RCP/rigid → dip @ AM 70–80 wt% (de Larrard 기하). Bazzoun 작은 SE→packing↑→σ↑(size=packing).
- 우리: DEM·de Larrard dip @ AM 70–85; **소성 연속체 MPM은 dip 재현 못 함**(material sweep로 증명, frame[4]).
- 인사이트: dip은 초기 강체 구 패킹(기하)에 산다 → DEM(또는 de Larrard)이 소유. porosity-incl-dip은 DEM.
- **McGeary 1961**(Furnas-dip 실험 원전, **소성변형 없음** 명시): 1size 62.5→binary 86(임계비 d_c/d_f≥**7**,
  삼각공극 0.154·d_c)→ternary 90→quaternary 95.1%. 우리 AM:SE 12:1(≫7, dip 깊음)·4:1(<7, 부분충전)이 조성별
  dip 깊이를 McGeary 무릎으로 설명 → **(조성×크기비) 기하항**(E-stiffness 항과 별개) 근거.
- **So 2021** φ_SE^crit=**0.13**(ball-milled aggregate) vs 우리 σ_ionic φc 0.195–0.20(mono) → 응집이 저-φ 침투
  허용 = SE-dispersion 축 후보. **Bouvard 2000** percolation 임계 = f(크기비): 0.32(r=1)→0.18(r=2) = dip의
  rigid-skeleton 기하 기원(alumina inclusion 균열이 하중분담 증거).
- **★ Bielefeld 2019 (구조-모델링) — Furnas dip을 *다루지 않음*(단봉 PSD)**: AM PSD = **uniform 단봉**만;
  **bi/tri-modal은 *향후 과제*로 명시 보류** → 그들 "입경 효과"(Fig5–6)는 단봉 입경 *크기* 효과(작은 입자→저-분율
  percolation)지 *분포* 효과(dip)가 아니다.  ⇒ ★ **dip은 그들이 비운 칸 → 우리 bimodal 12:4:1 + 정량 dip(AM 70–85
  wt%, de Larrard/McGeary)이 채움**.  단 그들 이상 조성(62/38~72/28 vol%)·전자 percolation 임계는 *강체-구 패킹* 산물
  이라 우리 dip의 *조성 위치*와 같은 기하 계보(비교는 추세만).
- **★ Bielefeld 2020 (σ-추가 후속편) — multimodal은 시도하나 *dip 미측정*(porosity 15% 고정)**:
  2020은 **trimodal 1:1:2(de Larrard ideal packing geometry, r_M=(√2−1)r_L·r_S=(√(3/2)−1)r_L) 한 케이스**를 시도하나,
  그 목적은 **이온 tortuosity 저감**(τ²_tri 5.55 < τ²_mono 6.40, vanishing-입경 극한)뿐 — **porosity는 15% 고정**이라
  ★ **porosity-vs-AM% dip(최소)을 *측정하지 않는다*.** ⇒ 우리 bimodal 12:4:1 + 정량 dip(AM 70–85 wt%, de Larrard/
  McGeary)과 비교할 **dip 데이터 없음**(그들 trimodal은 de Larrard *geometry*를 빌리되 *이온 τ* 관점). dip은 여전히
  그들이 비운 칸 → 우리(또는 de Larrard 기하)가 소유. 단 trimodal이 *τ²를 낮춘다*(packing 개선)는 결론은 우리 "bimodal
  packing↑" 방향과 정합.
- **★ Minnmann 2022(설계 Perspective, 정성)**: **tailored(bimodal/multimodal) PSD가 모든 축
  (확산·전자·이온 percolation·계면열화·GB) 최적**(Fig 6 4분면) + **작은 SE + 큰 CAM/SE 비 = 패킹밀도↑**
  (§3.1) → ★ **우리 bimodal 12:4:1 + Furnas dip의 권위 있는 정성 근거**. 단 *dip 위치/깊이는 이 논문에
  없음*(정성 "bimodal이 좋다"까지) → McGeary/de Larrard 기하(우리)가 *정량*을 소유. 우리 차별점 =
  정량 dip(AM 70–85 wt%)을 추가. **CAM 60–70 vol% 최적**(§2.1)이 우리 production core(AM 70–85 wt% ≈
  SE 30–50 % of solid)와 정합.

- **★ Luan 2025 AFM — 입경은 거의 같고 *분포 형태*가 다르다 (단봉 AM), 그리고 dip 데이터가 없다.**
  | 항목 | Luan (stated, SI Fig S2) | 우리 | 판정 |
  |---|---|---|---|
  | CAM 입경 | **NCM88 3–5 µm 단봉** | AM_P/AM_S **bimodal** (12:4:1 = AM_P:AM_S:SE) | ⚠ **단봉 vs bimodal** → dip 위치·깊이 다름 |
  | SE 입경 | **LPSC 1–2 µm** | r_SE 0.5–1.5 µm (**production ⌀1.0**) | ★ **거의 동일** |
  | 크기비 AM:SE | ≈ **2.7 : 1** (D50 추정) | mono 4:1~8:1 / bimodal 12:4:1 | ★ 우리 **mono-AM_S(4:1)** 케이스에 가장 가까움 |
  | 도전재 | Super P **60–80 nm** | Super P 0D 가정 | ★ 우리 가정과 일치 |
  | CAM wt% 범위 | **80–95 wt%** | corpus **60–95 wt%** | ★ **그들 전 범위가 우리 corpus 안** = 우리가 그들 설계창을 커버 |
  | porosity / Furnas dip | **측정 없음** | dip AM 70–85 wt% | ⛔ 대조 불가 |
  - ★ **Fan 2026 §3.5 입경 설계창 재확인**: 상용 LPSC **1–2 µm** 는 파쇄 임계(>3 µm) 아래 = **협동변형 영역**.
    우리 production **r_SE = 0.5 µm (⌀1.0)** 이 이온(Cronau 무손실 최대 크기) ∧ 기계(협동변형) 두 축 최적점에
    동시 착지한다는 사후 정당화의 **네 번째 사례**(산업 파일럿이 실제로 그 창 안의 분말을 쓴다).
  - ⚠ **그들의 "SE 함량 최적 ≈ 20 wt%"(Fig 7a)는 *패킹* dip 이 아니라 *전자 퍼콜레이션* dome** 이다.
    우리 Furnas dip(기하 패킹, porosity 축)과 **다른 물리** — 같은 그림·같은 표에 섞지 말 것.
    (우연히 둘 다 "중간 조성이 최적"이라 혼동하기 쉽다.)

- **★ 2026-09-26 추가 — [Shi20] λ-연결성 앵커 (정정판)** (`papers/shi2019_high_am_loading_particle_size_assb.md` §3 · §A.2 ⛔; ⚠ **LPS 유리 · NMC532-LZO · E_SE 18.5 무연화
  강체구 · DEM porosity 미보고 · 실험은 0.05 mA cm⁻² 첫 사이클 · 조건당 셀 1 개**)
  - θ_CAM (활성 CAM 부피분율, 최단경로 연결성) 은 원문대로 **로딩과 λ = D̄_CAM/D̄_SE 에 "as much"** 의존하고, 고-로딩에서 λ 가 가장 결정적이다
    (카드의 옛 "로딩보다 λ 에 훨씬 민감" 은 철회).
  - Fig 3d 판독 (digitized): θ 98 % 의 λ_min 은 65–75 wt% 에서 **1.6–2.1 로 평평**하다가 **≈78 wt% 에서 수직** (≈79.6 wt% 에서 λ 8 초과) — 사실상 **문턱 하나**.
    80 wt%: θ 80 % ≈ 3.9 · 90 % ≈ 5.9 · 98 % > 8. 실험 확인점: 80 wt% 에서 λ 3.33 → ≈62 % · λ 4 → ≈83 % · λ 8 → ≈91 % (155 mAh/g 대비, digitized).
  - 우리 이원 AM wt% 를 Shi 규약 (분모에 CNF 5 wt%) 으로 옮기면 **×0.95** (82 → 77.9 · 85 → 80.8) — 우리 core **하단**은 Shi 모델의 고-util 영역과 정합,
    **85 wt% 모서리는 λ 8 로도 90 % 불가** (밀도 재환산 전 잠정; 우리 AM 은 이봉이라 단일 λ 로 접히지 않는다).
  - dip(porosity 최저) ↔ λ_min(연결성) **직접 등치 금지** — 다른 양. SI Fig S2 (60 wt%) · S1b (80 wt%, CAM 5·12 µm 혼합) 가 "절대 크기가 아니라 λ" 를 두 번 보인다.

> 2026-10-13 추가 — `kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode` — SiO₂ 쌍봉 10+1.5 µm (크기비 0.15) 탭 밀도 1.38 → 1.18 g/cc · 건식 막 MIP 공극 32.2 → 36.1 % (10+5: 1.40 · 29.9 %) — 미세 분획 응집이 Furnas 틈 채움 이득을 뒤집은 실측 (SiO₂ 대리 · 섞는 비율 미기재) · 점착 없는 압밀 DEM 은 이 역전을 못 낸다.

> 2026-11-12 추가 — `onoda1990_random_loose_packing_uniform_spheres_dilatancy_onset` (Onoda · Liniger, Phys. Rev. Lett. 64, 2727–2730, 1990 · 유리 구 실험 · 계산 없음) — **무점착 균일 구 충전의 '느슨한 끝'** (McGeary 1961 의 단일 크기 진동 충전 62.5 % 가 조밀 끝이라면 이쪽은 반대 끝): 밀도 맞춘 액체 속 침강으로 유효 중력을 줄여 외삽한 가장 느슨한 안정 충전율 **0.555 ± 0.005** (g → 0 · 인쇄) · 유효 중력 축 1.00 에서 0.5975 [판독] · RCP 0.635 ± 0.005 (인용) · 전단 팽창이 시작되는 충전율도 0.550 ± 0.006 → 벽 보정 0.555 ± 0.006 (인쇄) · 마른 구는 0.61–0.63 에서 전단으로 0.59 까지 부푼다.  우리 쪽: dip · 조성별 충전은 '초기 강체 구 충전' 에 산다고 적어 왔는데 (이 절 머리) 그 **초기 충전율 자체 (침강 뒤 · 판이 닿기 전) 는 기록한 적이 없다** — 구로 이상화한 침대의 φ0 가 이 띠 (0.555–0.635) 에 드는지가 결과 전 대조 값이다 (맞추는 값 아님).  ⛔ 한정: 유리 구 250 µm · 단분산 · 무점착 · 자중뿐 — 원문이 인력 있는 입자를 정의에서 뺐고 (*"If spheres are strongly bonded, very loose, stable structures are possible"*, p.2727) 실제 황화물 가루는 더 느슨하다 (`faka2026_particle_size_consolidation_strain_lpscl` 4 µm 분말 ≈10 MPa 가압 중 47.5 % [그 카드 판독]).  흔히 쓰는 '느슨한 충전율 0.6' (`alizadeh2018_dem_adhesion_calibration_segregation_heap` 의 CoV_r) 은 이 논문이 인용한 Scott 의 값이지 이 논문의 결론이 아니다.

> 2026-12-01 추가 — `capece2014_porosity_prediction_particle_interactions_dry_coating_cohesive_powders` [Cap14] (M. Capece · Z. Huang · D. To · M. Aloia · C. Muchira · R.N. Davé · A.B. Yu, *Powder Technol.* 254 (2014) 103–113 · 실험 + 세 돌기 vdW 모형 + 경험식 · DEM 없음 · H 절 [Cap15] 의 앞 논문) — **점착 가루의 압밀 전 출발층 기공은 쌍 점착 ÷ 무게로 갈린다 (위 [Onoda90] 이 정의에서 뺀 쪽)**: Bo_g = F_vdW/W_g (분자 = 세 돌기 접촉 모형값 · z₀ 0.4 nm · 분모 = 호스트 한 알 무게) → ε = ε₀ + (1 − ε₀)·exp(−m·Bo_g^−n) · ε₀ 0.44 (비점착 구 random loose packing 근거로 **지정** · 맞춤 아님) · m 3.09 · n 0.224 (코팅 분말에 맞춤) [인쇄 p.7 식 (10)] · 측정 = FT4 날로 이력을 지운 무압밀 층 25 ml · ε = 1 − ρ_b/ρ_p (분모 = 호스트 진밀도) [인쇄 p.4] · APAP ≈11 µm 미코팅 ≈0.84 → 7 nm 실리카 코팅 ≈0.64 · 40 nm 실리카 ≈0.73 · 아스코르브산 ≈223 µm 은 코팅 전후 0.44–0.45 [판독 ±0.01] · 실험점의 오른쪽 끝 Bo_g ≈2 × 10³ (ε ≈0.79) [판독].
> · 우리 쪽 [카드 산술 · 추론]: ε₀ 0.44 = 충전율 0.56 = [Onoda90] RLP 0.555 ± 0.005 와 같은 자리 · 우리 침대 φ0 를 기록할 때 (위 줄: 기록한 적 없음) 같이 적을 것 = 층 준비법 (자유 낙하 · 컨디셔닝 · 다이 충전) · 분모 (진밀도 · 몇 상) · 쌍 점착 ÷ 무게 (혼합물이면 [Cap15] 식 (8) 의 조화평균 · H 절 줄) — 이 논문은 한 호스트의 중력 충전만 맞췄다 · 실입자 SE Bo ≈10⁶ ([Cap15] 줄 · 그 규약) 은 맞춤 자료 끝보다 세 자릿수 위라 식 (10) 으로 φ0 를 예측하지 않는다 · 덱 Bo_code (parcel 설계값) 도 넣지 않는다.
> · ⛔ 넘지 말 것: 제약 분체 · 공기 · 무압밀 (압밀 · 탈압 곡선 · Heckel 없음) · 분자는 잰 pull-off 가 아니라 모형값 · SAC 100 % 는 투입량의 기하 목표 (피복 실측 아님) · 맞춤 계수 m · n 둘 (그림 6 은 외부 검증 세트가 아니다 — 그림 5 맞춤에 같은 분쇄 이부프로펜이 들어 있다) · 미코팅 거칠기 가정 셋의 r² 0.884 · 0.896 · 0.931 [인쇄 그림 9] · 가동 중 믹서의 쌍 점착 · 이종 쌍 결합 규칙은 주지 않는다.

> 2026-11-12 추가 — `yano2023_eepa_bimodal_size_plasticity_compression_dem` [Yano23] — **크기 이원 (크기비 4) 의 최적 작은 입자 몫이 접촉 소성으로 옮겨진다** (EEPA DEM · NCM 물성 구 · 400 MPa · 중앙 0.8 원통 · 뺀 뒤로 추정 [카드 추론]): 공극 (Vf 0 · 0.1 · 0.3 · 0.5) λp 0 = 0.421 · 0.390 · **0.286** · 0.324 / λp 0.38 = 0.379 · 0.309 · **0.237** · 0.252 / λp 0.5 = 0.351 · 0.301 · 0.233 · **0.217** / λp 0.7 = 0.300 · 0.240 · 0.214 · **0.198** [벡터 판독] — 탄성 쪽 최적 0.3 은 원문이 든 실험 · 앞 계산 (refs 34–35 · 28) 의 ≈0.3 과 같고 소성 쪽은 0.5 로 간다.  ⇒ 이 절의 *"dip 은 초기 강체 구 패킹 (기하) 에 산다 · 소성 MPM 은 dip 을 일부 지운다"* 와 **같은 방향의 DEM 쪽 외부 사례** (기전 다름: 접촉 강성비 + 하중 연화 · 형상 유동 아님).  크기비 4 = 우리 AM_S : SE ≈ 4 : 1 (McGeary 임계 7 아래 · 부분 충전) 과 같은 비.
> · ⛔ 두 크기가 같은 재료 · 같은 λp (강성 · 밀도 대비 0) · 점 넷 (본문의 'Vf 0.4 이상' 점은 그림에 없다) · 시드 · 반복 [미확인] → dip 위치 · 깊이 값을 우리 AM : SE 복합에 옮기지 않는다 · 결과 전 대조 항목 후보 (같은 재료 크기비 4 대조 팔을 둔다면): 탄성 최적 Vf ≈ 0.3 · 소성 (λp 0.7) 0.5.

> 2026-11-16 추가 — `german2014_coordination_number_powder_densification` [German14] (R. M. German, Powder Technol. 253 (2014) 368–376 · 문헌 113 쌍 모음 + 맞춤 · 계산 · 실험 없음) — **평균 배위수 ↔ 상대밀도 한 식 N_C = 2 + 11f²** (식 9 · 표준오차 1.0 = 측정 오차 ±1) · 세 고정점 ≈3 (f 0.31) · 6.2 / 6.7 (무작위 느슨 0.58 / 조밀 0.63) · 13.9 (완전 치밀 12 편 평균) · 기울기 22f → **상대밀도 1 %p 당 0.12–0.14 (f 0.55–0.64) · 0.19–0.20 (f 0.84–0.90)** [카드 산술] · 표 1–4 의 DEM 13 행은 식 (9) ±1 안 (RMS 0.46 [카드 산술]) · 압분 청동 12 점 (다이 [71] · CIP [118] · 같은 밀도에서 다이 − CIP 0 … +0.3) 에는 식 (9) 가 약 1 높고 식 (7) 14 − 10.4(1 − f)^0.4 · Arzt 1982 식 (11) 이 더 가깝다 [카드 산술 · 같은 자료로 만든 모형이라 독립 아님].
> · ⛔ 단분산 · 무거운 큰 입자 (납 · 강 · 청동 · 구리 · 텅스텐) 의 **평균** Z — 부분 배위수 · 크기비 · 하중 아래 측정 없음 (크기 분포 = 2 배 지름 납 구 완전 치밀 13.0–13.8 한 줄) · 그림 5 범례 'LPS' = 액상 소결 → 우리 12 : 4 : 1 침대 (real_14 수 평균 6.12 · SE–SE 4.41 [nadeem2023 카드 접촉 수 · 카드 산술] ↔ 식 (9) 9.84 @ f 0.844) 에 값을 쓰지 않는다 · 쓸 것 = 순수 SE (단분산) DEM 의 Z(f = 1 − ε_sphere) 를 식 (9) ± 1 · 청동 자료 · Arzt (11) 와 같은 축에 두는 **결과 전 대조선** (새 런 0 · 값 맞춤 금지 · frame[4]).
> 2026-11-16 추가 — `ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation` [Ebner13] — **벽 옆 작은 입자 몰림 (실측)**: 집전체 옆 (16 개 전부) · 위 표면 (압연 전극만) 에서 PSD 가 작은 쪽으로 · 시작 거리 ≈ 평균 입경 · 거리–지름 선형 (그림 2b · S6 · z 2 µm 칸 · 입자 중심 + 부피 등가 지름) · 면 평균 기공은 높이로 뚜렷한 변화 없음 (S6 캡션) · 원문 해석 = 경계의 대칭 깨짐 + 압연 때 큰 입자 중심이 몸통 쪽으로 밀리고 작은 입자가 위 빈자리를 채움 → 우리 DEM 침대 (바닥 벽 · 판) 의 z 별 PSD · 기공을 같은 꼴로 그려 견줄 **결과 전 대조 항목** (기하 충전 효과 = DEM 소관 · 액체 LIB NMC111 · 영상 PSD D10/D50/D90 ≈ 6.3/11.7/22.8 µm 지름 [판독 + 카드 산술] — 레이저 회절과 겹침).

> 2026-11-16 추가 — `stershic2015_fabric_tensor_calendering_nmc_xct_dem` [Stershic15] — **배위수 정의 함정**: z = n_c/n_p (p.542 · 쌍을 몇 번 세는지 [미확인]) · 표 4 CT 0.32–1.61 (0 bar) → 0.94–1.53 (2000 bar · 저자: 워터셰드가 입자 사이에 빈 띠를 넣고 쌍당 접촉 하나만 세어 작게) ↔ DEM 1.33–2.39 → 5.40–6.39 · [German14] N_C = 2 + 11f² 를 DEM Φ 에 넣으면 4.1–6.0 → 7.2–7.5 [카드 산술] — z 로 읽든 2z 로 읽든 두 상태가 함께 맞지 않는다 → 우리 상별 CN 을 문헌과 견줄 때 '쌍 세기' 정의를 먼저 적는다 · 원문 문장 대조: *"exceed 6 after 2000 bar"* = 8 런 중 4 · *"ratios … fall well within the range"* = 92 % f′ (4.17) 가 CT 범위 (0.95–3.38) 밖 [카드 산술] · 96 % 복셀은 z 가 준다 (1.605 → 1.530 · *"an indication of particle splitting"*).

> 2026-11-16 보강 — `lyu2025_3d_dem_drying_calendering_lib` [Lyu25] — **배위수 정의 · 그림 ↔ 본문**: C_n = n_c^(b)/N_b (식 24 · [45] 귀속 · 쌍 세기 미기재 — 한 번 세면 Z 의 절반 · 압연 끝 8.3 → Z 16.6 은 구 충전으로 어색해 보통 Z 로 읽힌다 [카드 추론]) · 건조 끝 그림 6 ≈3.45 ↔ 본문 3.6 · 압연 끝 그림 7c 8.10 ↔ 본문 8.3 [판독] · 압연 초기 3.6 → 2.28 (−37 % · 원문 *"decreased slightly"* · 거친 위 표면 + 결합 끊김) — 우리 상별 CN 을 문헌과 견줄 때 '쌍 세기 · 그림 ↔ 본문 값' 을 함께 적는다 (값 전이 0 · 액체 LIB · AM + CBD).

> 2026-11-17 추가 — `berkenkemper2023_compressibility_descriptors_binary_mixtures_deformation` [Berk23] — **실험 이원 혼합의 기공–조성 곡선은 Furnas 골짜기가 아니라 '무른 쪽 지배' 의 볼록 + 85 % 의 얕은 극소.**  DCP (x50 62 µm) + MCC (102 µm) · TA (124 µm) — 크기비 0.61 · 0.50 · 300 MPa 뺀 뒤 기공이 선형 규칙 아래로 볼록 · 85 % (w/w) (= DCP 약 9 vol% [카드 산술]) 에서 MCC_DCP 6.43 < 순수 MCC 6.88 · TA_DCP 7.37 < 순수 TA 7.80 % (≈0.45 %p) [판독 · 원문 언급 없음 — 원문은 *"No markable changes in porosity can be seen from a weight fraction of 70% upwards"* · 퍼콜레이션 문턱 추정 p.4] · 원문의 인장강도 설명 = DCP 가 파쇄로 빈 곳을 채움.
> · 우리 쪽: 우리 Furnas dip (DEM · AM 75–85 wt% · 12 : 4 : 1 기하 충전) 과 같은 꼴로 읽지 않는다 — 크기비 · 기전 (파쇄 · 소성 지배) · 다수 상이 다르다 [카드 해석] · 결과 전 대조 항목 후보 = 곡선의 꼴 (선 아래 볼록 · 얕은 극소 유무) 만 · 극소의 유의성 [미확인 · sd 숫자 없음].

> 2026-11-22 추가 — `ohsaki2021_liquid_phase_shaking_li3ps4_size_control_fine_li2s` [Ohsaki21] — **'5 µm 구 조밀 충전 → 틈 ≈1.1 µm → 작은 SE 로 채운다' (p.1 · 근거 [13] = `sakuda2016_…`)** = 사면체 틈 내접구 0.2247·D (1.12 µm · 팔면체 0.4142·D = 2.07 µm [카드 산술] — 원문은 어느 틈인지 안 적음) · 원료 Li₂S 크기로 Li₃PS₄ 를 1382 (인용) → 227 → 93 nm 로 줄이는 합성 동기.
> · 우리 쪽 [우리 산술 · 단분산 조밀 충전 가정]: 크기비 12 : 4 : 1 (r_SE 0.5 µm → 지름 12 · 4 · 1 µm) 의 SE/AM_S = 0.25 → AM_S 사면체 틈 0.90 µm 보다 약간 크고 팔면체 1.66 µm 보다 작다 · AM_P 사면체 틈 2.70 µm 에는 들어간다 · 같은 AM_S (4 µm) 옆이면 코퍼스 ⌀3.0 µm SE 는 그 두 틈 어디에도 안 들어간다 (코퍼스 AM 크기는 케이스마다 다름) — Furnas dip 크기비 탐색의 기준선 (정성) · ⛔ 실제 침대는 무작위 · 다분산 · 판상 SE (종횡비 3–6 · 이 논문 표 1) 는 구 규칙 밖 · 이 논문은 기공 · 충전 밀도를 재지 않았다.

> 2026-12-06 추가 — `nam2026_particle_packing_theory_assb_composite_electrode` [Nam26Pack] (S. W. Nam · … · W. Cho · D.-J. Yoo, Nat. Energy (2026) · DOI 10.1038/s41560-026-02168-6 · 실험 + SEM 디지털 트윈 · 2D 전기화학 모형 + 2D DEM 충전 화면 · 12-06 Claude API 묶음) — **AM 92 wt% 의 한계 = AM 목 (neck) 기공이 SE 망을 끊는다 → 9 µm + 4 µm (70 : 30) '삼봉' 으로 2D τ 19.0 → 8.5 · void 9.4 → 5.4 %**
> · 원문 [인쇄 SI Table S8 · S11 · 본문 p.6]: 76 / 84 / 92 wt% (AM-4 + SE-1) 의 2D τ w/ void 2.6 / 4.2 / 19.0 · w/o void 2.1 / 2.4 / 4.2 · 측정 밀도 3.38 → 3.49 g cm⁻³ (92 wt% AM-4 → 삼봉) · 2D DEM 충전 밀도 (삼봉 · SE 밀도 1.8) 90.04 % · SE 12.21 → 22.97 vol% 에서 88.83 → 90.30 % (단조 증가) · 3 C 과전압의 67.9 % = 양극 이온 수송 (Fig. 3j).
> · 우리 쪽: 2D DEM 화면은 작은 AM 분율 10–90 % 에서 충전 밀도가 단조 감소 (내부 극대 없음 [판독 Fig. 4e]) — 우리 Furnas dip (DEM · AM 75–85 wt% · 3D) 과는 추세만 견준다 · 그 DEM 은 void 를 < 3 % 로 채워 목 기공을 지우므로 DEM τ 순위 (단일 4 µm ≈6.5 < 삼봉 ≈9.3 [판독]) 가 실험 (19.0 > 8.5) 과 거꾸로다 → 검증 표적은 실험 표 (Table S8 · Fig. S4) 에서 가져오고, 기공을 출력으로 남기는 우리 DEM 이 그 빈칸 (기공 ↔ AM 함량 ↔ τ) 을 채운다.
> · ⛔ 2D 원판 DEM · 'packing density' 정의 · 접촉 수 · 배위수 없음 (카드 §14) · 절대 충전 밀도 비교 금지.
> · 2026-12-08 덧붙임 (저자 코드 commit daf6e61a 를 직접 읽음 · 카드 '코드 저장소 리뷰' 절): **'packing density' 정의 닫힘** = 침강 침대 (AM + DEM SE 원판) 의 (CAM ∪ SE) 면적 분율 · 바닥 0–90 µm 띠 (Y_CUT = 0.45 × 200 µm) — 'CAM skeleton' 이 아니다 (카드 §14 ⑭ 해소 · 위 ⛔ 줄의 '정의' 항목은 이것으로 대체).
> · τ 구조의 SE 양은 조성이 아니라 규칙이 정한다 (`fill_of_void = 0.92` → SE = 0.92 × 비-CAM 면적). 예제 (단일 4 µm · f 0.4/0.4/0.2) 는 DEM SE 17.08 % → τ 구조 SE 31.24 % · void 2.72 % (실측 92 wt% AM-4 = SE 16.3 · void 9.4 % · Table S8). micro-gap (ε* = 스캔 상한 1.4 µm) 이 CAM 성분을 976 → 1146 (= CAM 원판 수) 으로 만들어 **AM–AM 접촉을 모두 끊는다** → DEM τ 는 목 기공 · 접촉 막힘을 구조적으로 못 본다 (위 '순위 반대' 의 코드 근거) · CAM 충전 ↑ ⇒ SE ↓ ⇒ τ ↑ 라 두 화면 기준이 서로 당긴다 [추론].
> · τ 정의 (§J): Porespy `tortuosity_fd` 의 τ = φ_eff × F (= φ_eff / D_eff · D_bulk 1) = 우리 **tau2** · φ_eff = 관통 영역 분율 (우리 φ_SE = 비관통 포함 전체). NetworkX 'local tortuosity' = 임의 한 쌍 경로 ÷ 직선 거리 → `tau_geo_SE_dij` 아님. 예제 DEM τ_x 7.38 · τ_y 5.66 · 평균 6.52 [카드 산술] ≈ Fig. 4g AM-4 ≈6.5 [판독] → 그림 τ 가 x · y 평균일 가능성 [추론 · 원문 확인 필요].
> · 한계 (코드): 시드 40 고정 · 메타에 null (`_get('SEED')` 대소문자) · 배치 실행기에 조합 하나뿐 (Fig. 4 격자 · S33 10 회 없음) · COMSOL · 3D 모형 · 학습 자료 · YOLO 가중치 (Drive 링크) · SAM 3 (승인제) 저장소 밖 · 단면 'minute dilation' 은 `iterations=0` (팽창 없음).
> · 카드 정정 (12-08 크롭 재판독 · §5.6 본문은 그대로): Fig. 3d 92 wt% 3 C 실제 ≈36 · 이상 5 C ≈86 / 3 C ≈141 mAh g⁻¹ (12-06 쪽그림 값 ≈20 · ≈115–135 · ≈155–175 를 대신) · Fig. 3j 실제 5.1 % = 음극 전하 이동 (확산 아님 · 실제 쪽 확산 조각 없음) → 전하 이동 절대값이 실제 ↔ 이상에서 같다 (양극 0.041 ↔ 0.039 · 음극 0.032 ↔ 0.031 V [카드 산술]).
> · 우리 쪽: §7c '우리' 열은 비워 둔다 (`our_dem_baseline.md` 자리표시) — 각 행을 채울 우리 3D DEM 출력 (압밀 기공률 · 띠 AM ∪ SE 고체 분율 · Furnas dip · `tau2_ion_<mode>` · 관통 SE 분율 · `f_ion_<mode>` · 배위수) 은 카드 '코드 저장소 리뷰' 절 표. 같은 정의 대조 경로 = Porespy `tortuosity_fd` 를 우리 침대 (복셀 · 단면) 에 걸기.

## E. 우리 계산이 문헌을 "검증/교차검증"하는 지점 (강점으로 쓸 것)
- ★★ **Giannis 2021 의 β 가 정말 자유변수인지 — 우리가 저자보다 잘 판정할 수 있다** (2026-08-25 신설,
  카드 `papers/giannis2021_stress_based_multicontact_dem.md` §4.6):
  eq 10 에서 β 와 ν 는 **항상 곱으로만** 등장하는데, 논문의 4개 보정값을 그 곱으로 다시 쓰면
  **β·ν = 0.787 (고무 단일 구) / 0.800 (고무 침대) / 0.825 (하이드로겔 침대) / 1.241 (유리)** —
  **E 가 23.3 kPa → 65 GPa 로 2.8×10⁶ 배 변하는 동안 1.58× 폭 안**에 들어오고 셋은 ±2.4 % 로 뭉친다.
  저자들은 이 조합을 **보고하지 않았고**, β 단독의 3.1× 차이를 "뻣뻣하면 접촉면적이 작아서"로 설명한다 —
  그 차이의 **2.08배는 그냥 ν(0.5→0.24)** 이고 남는 건 1.5× 뿐이다.
  ⚠ **남은 1.5× 를 물리로 귀속할 수 없다**: 보정항은 **배위수 C 에 비례**하는데 유리 케이스는 입자 **17개**(원통)라
  C 가 514-입자 침대보다 낮을 것이고, **논문이 C 를 한 번도 보고하지 않아** 분리 불가.
  ★ **우리는 침대의 C 를 정확히 안다** ⇒ `ΔF/F = k·β·ν·C·(δ/d)` 를 우리 침대에 걸어 **C-보정된 β 를 재추출**하면
  논문이 못 한 분리를 할 수 있다. 성공하면 결론은 **"β 는 자유변수가 아니다 (β ≈ 0.8/ν)"** — 원저자보다 앞선 기여.
  (그 가설대로면 우리 LPSCl ν=0.37 → **β ≈ 2.1–3.4**, 새 보정 없이 쓸 값.)
  ⚠ **논문의 주장이 아니라 우리 재분석**이다 — 4점·3재료·C 미보고. 인용 시 반드시 그렇게 표기.
- **★ Minnmann 2021 JES = 우리 porosity·σ_ion·τ 앵커의 1차 출처 + 최강 same-material 실험 검증**:
  σ_ion,eff 0.17 mS/cm @42 vol% NCM ⊂ 우리 DEM σ_ionic 0.04–0.18; 복합 porosity 13–17 % ≈ 우리 real_14 15.6 %;
  τ_ion²(Eq 4) = 우리 τ_Laplace,eff 정의; "fine SE→σ_eff↑ = packing/τ" 결론 일치; utilization(ion+e 둘 다
  연결) = 우리 dead-AM. (frame[4] 외부 실험 앵커 — 같은 NCM/LPSCl 매트릭스.)
- ★ **Bielefeld 2019 = 우리 *구조 파이프라인*의 가장 가까운 peer + 우리 3대 novelty의 정확한 위치를 드러냄**:
  Janek 그룹 자신의 GeoDict 구조-모델링이 (i) 구조를 *랜덤 배치*(우리는 *압축해 예측*), (ii) σ를 *안 풂*(우리는
  Kirchhoff/Holm 삼중항), (iii) *단봉 입경*(우리는 bimodal+dip)이라, **"공정→구조 예측 + 접촉망 σ + 소성 morphology"**
  세 portion이 *정확히 그들이 비운 칸*에 들어감.  ★ **같은 그룹의 후속 Bazzoun 2026이 *바로 그 σ 솔버*(RNM/Holm)를
  추가** = Bielefeld(percolation, 2019) → Bazzoun(RNM σ, 2026) → 우리(σ 삼중항+MPM) 라는 *그룹-내부 진화*가 우리
  방향이 옳다는 증거.  percolation 추세(작은 입자→percolation↑·utilization·active interface·β=0.41·good-perf
  porosity ~21%)는 frame[4] 구조 descriptor 교차검증(σ 절대값은 그들이 없어 불가).
- ★ **Bielefeld 2020 = 그룹-진화 가운데토막 + σ-추가가 우리 방향임을 보이는 증거**: Janek 그룹의 σ-솔버는 **2019(σ
  없음) → 2020(*이 논문*: 연속체 flux-PDE σ_eff+τ²+바인더, 같은 1저자) → Bazzoun2026(RNM/Holm constriction σ+실험)** 으로
  *스스로* 정교화돼왔다. ★ **2020 = 우리(contact-network constriction) 방향으로 가는 *중간 단계***: 연속체 flux-PDE는
  granular 점접촉 좁힘을 빼서 σ를 *상한*으로 평가하고, Bazzoun과 우리는 그 constriction을 *되돌려* 넣는다. ⇒ "공정→구조
  예측 + **granular constriction σ 삼중항** + MPM 소성"이라는 우리 3대 portion은 이 그룹이 *걸어온 궤적의 자연스러운 끝*에
  놓인다 (positioning 최강 근거). + 바인더도 같은 궤적: 2019(carbon-free 배제) → **2020(*처음으로* CBD를 ASSB 미세구조
  모델에 추가)** → 우리(voxel σ-블로킹 + Hong/Lee 실험 cross-check + MPM/DEM void-fill 역학). σ_eff 추세(CAM↑→σ↓·
  porosity↑→σ 2×·Bruggeman 4× 과소·고-AM abrupt drop)는 frame[4] 구조 descriptor 교차검증(σ 절대값은 *연속체 상한*이라
  *추세*만; 절대 교차검증은 Bazzoun RNM·Minnmann 실험 소유).
- Bazzoun RNM(Holm+Kirchhoff) = 우리 네트워크 솔버 → 같은 물리, 추세 일치 (frame[4] 독립 교차검증).
- Bazzoun 실험 σ_eff,ion + 다중압력 = 우리가 부족했던 **외부 실험 앵커** 제공.
- Varkey E_SE=10.58·floor 21/37 % = 우리 "E 강성 → floor" 가설의 stiffer-SE 데이터점.
- Varkey 탄성→소성 무릎 ~100 MPa = 우리 Heckel P_y 138 재현(소재 일반성).
- ★ Minnmann 2022 §5.4 = Janek 그룹 리뷰가 **"미세구조 mechanical model을 echem·thermal과 결합 + CAM을
  다른 형상·크기·탄성으로 재고"를 명시 요구** → **우리 DEM(transport σ 삼중항)+MPM(소성 SHAPE morphology)
  분업이 그 권고의 직접 구현**. "구형 CAM 권고 + 비구형 재고"는 우리 MPM SHAPE 소성 간극 + Varkey/Bazzoun
  "구=타협" 한계와 같은 계보 → **frame[5] 분업이 문헌 권위로 정당화.**

- **★★★ Luan 2025 AFM — 이 문헌의 핵심 주장을 *우리가 숫자로 갖고 있다* (E축 최상급 사례).**
  Luan 의 논문 제목·서사 전체가 "**이온 flux 와 전자 flux 는 두께를 가로질러 정반대 프로파일**"(Fig 3c)이라는
  개념 위에 서 있는데, 정작 그 비대칭을 **정량화하지 않는다**(그림은 모식도, 시뮬은 방전시간 s 단위 비교).
  **우리 STEP4 운전-φ(z) export 는 그 값을 직접 준다: 2C 옴강하 = 전자 0.01–0.03 mV vs 이온 84–90 mV.**
  - ⇒ 발표/원고 문장: *"문헌은 이온/전자 flux 비대칭을 개념으로 제시했고(Luan 2025), 우리 STEP4 는 그것을
    ~10³–10⁴ 배의 옴강하 비로 정량한다."* — **frame[4] 교차검증**(서로 보정한 적 없는 두 경로).
  - ⚠ **프레임 정합 필수**: 우리 φ 비교는 **@1C 운전 프레임** 값이어야 한다(@1V 수송프로브는 비운전 —
    CLAUDE.md 필드 라벨링 규약). Luan 은 0.1–1 C 운전이므로 @1C 프레임끼리 비교.
  - ★ **총량 보존 게이트의 방법론적 승인**: Luan 실험 3배치(93:6:1 / 91.5:7.5:1 / 90:9:1 재배치)와 COMSOL
    Table S1(0.1875·0.25·0.3125, 평균 0.25 고정) **둘 다 총량을 고정하고 위치만 바꿨다**. 우리
    `--poro-grad` 의 "총 porosity 고정, 프로파일만 이동 + 마지막 pass UNGATED 폴백" 설계와 **같은 규율** ✓
  - ★ **반증 가능한 예측 하나 (우리가 먼저 맞힐 수 있다)**: Luan DRT 는 **positive 가 10⁰–10¹ s 대역에서
    오히려 저항이 높다**(SE-lean 93 % CAM 층의 국소 단거리 이온수송 제한, stated)고 인정한다.
    우리 STEP4 층별 반응분포도 **SE-lean 층에서 국소 과전압 증가**를 보여야 한다 — 보이면 층내 국소
    이온부족을 잡는다는 증거, 안 보이면 정량화된 모델 한계(frame[4]).

- **★ Alabdali 2023 (`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`) — 우리가 *그 논문의 데이터를 사용 가능하게 만든* 사례 3건.**
  - ★★ **(검산 1) 축 단위가 성립하지 않는 D_eff 를 해독했다.**  Fig 4b 좌축은 `D_eff [dm² s⁻¹]` 인데 이 단위로는
    물리량이 성립하지 않는다.  그런데 본문 정의 **τ = √(η/D_eff)** 에 **Fig 3b/3c 에서 읽은 η(≈22 %(건조) /
    26–28 %(50 % 압연))** 를 대입하면 **찍힌 τ_g 를 소수 첫째자리까지 재현**한다(10.24 vs 10.17 · 2.21–2.31 vs 2.21).
    ⇒ **플롯된 D_eff 는 "벌크 대비 %"** 이고, 그러면 **formation factor = 0.21 % → 5.25 %** 로 **비로소 인용 가능**해진다.
    논문은 이 연결을 하지 않는다 — **우리가 이은 것**.
  - ★ **(검산 2) 조성 wt% ↔ vol% 교차검증.**  stated 69.0 / 27.6 wt% 를 문헌 밀도(NMC622 ≈ 4.7 · LPSCl ≈ 1.64 g cm⁻³,
    ⚠ **논문 미제공, 우리가 대입**)로 환산하면 **AM:SE = 46.6 : 53.4 vol%**, Fig 3b 판독은 **48.8 : 51.2** —
    ±3 %p 이내.  ⇒ "69/27.6 은 wt% 다"라는 해석과 우리 Fig 3b 판독이 **서로를 검증**한다.
  - ★ **(검산 3) Fig 4c 는 Fig 4a·4b 에서 재생된다.**  digitized δ_e/τ_g 를 직접 계산해 최대값으로 정규화하면
    Fig 4c 막대와 일치하고 **최대 위치도 40 %** 로 같다 ⇒ **세 패널의 digitize 가 상호검증**됐다
    (우리 digitize 신뢰도의 자체 감사).
  - ⚠ **반대로 우리가 그들에게 요구할 자리**: **격자수렴**.  그들은 voxel 크기조차 안 적었고 우리는 같은 종류의
    복셀 FV 에서 격자만으로 σ_e 비가 **+42.15 → +8.49 %**, σ_ion 비는 **부호까지 뒤집힌다**는 것을 실측해
    **자기 헤드라인을 철회**했다(SR-01).  ⇒ **"우리가 문헌을 검증하는" 축이 아니라 "우리 규율이 문헌보다 앞선"
    축**으로 쓸 것.

> 2026-10-13 추가 — `lee2026_unveiling_ptfe_dry_electrode_digital_twin` — NCM 85 wt% 실측 σ_ion 0.030–0.049 mS/cm ↔ 우리 ps45 Hertz 0.0587–0.0893 (81.6 wt%, σ₀ 1.5) = 같은 자릿수 · CAM 적은 쪽이 높은 방향.  그들 수송 tortuosity 5.34 · 3.42 (우리 산술) = 우리 Tabor 2.78–4.12 ~ Hertz 5.03–7.24 띠 안 (φ_SE 0.235 ↔ 0.28–0.30 — 자릿수 대조까지).
> 2026-10-13 추가 — `jarray2019_cohesion_driven_mixing_segregation_drum` 인쇄 식 (11) · (14) 오류를 우리가 찾음 (고친 식으로만 Fig 6a 재현) · `lacey1954_particle_mixing_theory_index` Fig 11 = 식 19 재현.
> 2026-10-13 추가 — `otani2023_ionic_conductivity_path_resistance_separation_model` — 경로 · 접촉 분해 모형 (τ_all = τ_macro · τ_micro) 이 ps45 다섯 침대에서 우리 Hertz tau2 의 0.94–1.02 배 [카드 산술] — 모형 대 모형의 일치이고 실험 앵커가 아니다.

> 2026-10-13 추가 — `gandla2026_layered_cathode_degradation_diagnostics_review` — 그림 5h (Park 2025 ACS Nano 재수록): XCT NCM–NCM 배위수 최빈 ≈4.5 · ≈5.5 · ≈5–6.5 (NCM : SE 70:30 · 80:20 · 85:15, 판독 ±0.5) — DEM AM–AM CN 과 같은 양 (접촉 판정 · CT 분해능 · 질량/부피 기준 미기재 → 모양 · 방향만).
> 2026-11-12 추가 — `park2025_high_loading_cathode_cam_ratio_coordination_chemomechanics` — 위 줄 (gandla2026 그림 5h) 의 **원전**.  NCM–NCM 배위수 = XCT (복셀 0.65 µm · 시야 2 × 2 mm²) 분할 + **기공망 모형** 의 '연결' 수 · 조성 = **NCM : LPSCl 질량비** 70:30 · 80:20 · 85:15 (탄소 3 phr 따로) · 셀 전체 300 MPa 2 분 조립 (촬영 때 압력 · 연결 판정 기준 (거리 문턱 · 분리) 미인쇄).  평균 4.8 · 6.5 · 7.4 (인쇄) · 그림 2e 벡터 판독: 표준편차 2.43 · 2.63 · 3.08 · 최빈 5 · 5 · 6 · P(CN ≤ 2) 16.0 · 4.1 · 3.0 % · P(CN ≥ 10) 4.6 · 13.2 · 23.7 % (분포 합 1.00 · 평균 4.88 · 6.55 · 7.40 재현).
> · 우리 DEM `am_am_cn` (LHS-130 · 같은 질량비 축 `am_pct`) 중앙 3.91 · 4.92 · 5.36 · 입자간 표준편차 중앙 2.08 · 2.60 · 2.47 [우리 · 작업 가지 `docs/data/lhs_handover_20261001.csv` 읽기] — **방향 · 퍼짐 같음 · 값은 0.9–2.0 낮음** (Park 85:15 평균 7.4 > 우리 130 행 최댓값 6.63).  "같은 양" 이 아니라 **같은 이름 · 다른 연산자** (겹침 δ > 0 ↔ 복셀 하나 안의 근접 연결일 수 있음 · 입경 분포 · 상태 · 경계 입자 처리 다름) → 결과 전 규칙: 우리 쪽을 겹침 · '틈 ≤ 0.65 µm' 두 연산자 + 벽 입자 제외 값으로 함께 내고 모양 · 방향만 견준다 (값 맞춤 금지 · frame[4]).
> 2026-10-27 추가 — `zhou2026_gyroid_structural_electrolyte_stiffness_ionic_tradeoff` — 원문 식 (1) 은 고체가 등위면의 어느 쪽인지 적지 않는다 → 우리 독립 복셀 FV 재현이 판정: **시트형 (−s ≤ F ≤ s) 만** 표 I 8 점 −0.3 … +1.1 % · 표 II 18 점 0.0 … +2.1 % 로 맞고 네트워크형 (F ≥ t) 은 +15 … +45 % (`litdb/figures/zhou2026_…/ours_voxel_fv_reproduction.csv`) — 같은 기하 · 같은 방정식의 **해법 검증 (verification)** 이지 물리 검증이 아니다.

> 2026-11-12 추가 — `kawaguchi2018_dry_coating_model_se_particle_powtec` — AM–AM 접촉 수의 **2D 단면 실험 계수** 한 예 (모델 물질 Na₂SO₄ + NCM111 · 360 MPa 압분체 · Ar 이온 연마 단면 SEM · 1000 입자 · 접촉 판정 기준 미기재): 접촉 수 0…7 의 빈도 [판독 Fig. 10] → 평균 **3.17** (진동 혼합) · **1.04** (막자 혼합) · **0.57** (건식 코팅) [카드 산술] · 접촉 0 인 입자 1.6 · 31 · 59 % (원문 *"60% of NCM particles did not contact with other NCM particles"* p.587).  고체 중 NCM 부피 몫 0.565 · 0.565 · 0.687 [카드 산술].
> · 우리 DEM `am_am_cn` (LHS-130 중앙 3.91 · 4.92 · 5.36 @ AM 70 · 80 · 85 wt% — 위 park2025 줄) 과 **같은 이름 · 다른 연산자** (2D 단면에서 보이는 접촉 ↔ 3D 구 겹침) 이고 재료 · 입도도 다르다 → 값 대조 아님.  쓸 것 = (a) 혼합 상태에 따른 **방향** (응집 > 부분 피복 > 코팅) (b) 실험이 셀 수 있는 관측량 정의 — 우리 침대를 평면으로 잘라 같은 단면 계수를 뽑으면 실험 대조가 선다 (미실행 · 제안).

> 2026-12-08 추가 — `patra2026_imaging_segmentation_reconstruction_transport_review` [Patra26] — 리뷰가 말로만 경고한 '복셀 해상도 · 부분부피' 불확실성 (p.40 · p.42) 을 우리는 합성 기하에서 수치로 쟀다: SDCP 표현부피/참부피 4.311 (vox 0.4) → 0.238 (vox 0.15) (CL-25 · 상별 부피 원장) · MPM `d_h/dx ≳ 3.5` 규칙 (잔여 의존 ≈4 %) · 복셀 원점 이동 8 팔 factorial — 리뷰의 '분할 · 재구성 전략별 신뢰구간' 권고 (p.41) 와 같은 방향 · 실영상 협업 때 보고 규약 (특징 크기/복셀 · 상별 표현부피/참부피 · 원점 앙상블) 으로 내놓을 수 있다.  ⚠ 검증할 '값' 은 없다 (리뷰가 정량을 내지 않음) — 방법 강점 서술.

## F. 우리가 아직 못 하는 것 / 흡수할 것 (정직 목록 → 향후)

- **★★ F-SHAPE1 · 우리는 *형상 관측량*이 없다 — [Xu23] 가 그 자리를 보여준다** (2026-09-11 신설,
  `papers/xu2023_realistic_am_shape_cgmd_calendering.md`; ⚠ 액체계 LIB · NMC111 AM · digitized).
  우리 MPM 은 **진짜 소성 형상변화**를 하는데 보고하는 morphology 는 **이미지(vis_zoom)와 coverage** 뿐이다.
  [Xu23] 는 GeoDict 로 전 입자에 **Krumbein 구형도 `(bc/a²)^⅓`** 를 매겨 **분포**로 낸다.
  ⇒ **분포 하나가 이미지 열 장보다 반증 가능하다.**  구현은 가볍다(watershed 분리 → 타원체 피팅 → 히스토그램).
  ★ 비교 기준선까지 온다 — *"AM(E 135 GPa, 96 wt%)은 CD 36–42 % 에서 모드 −0.04 ~ −0.06"*.
  ⚠ **선결**: 플래튼 정지 결함 트랙(SR track 2, `docs/mpm_platen_kinematic_stop_defect.md`) — 구형도는
  **정지 프레임의 함수**라 그 트랙이 닫히기 전 값은 porosity 와 같은 병을 앓는다.

- **★★ F-RVE1 · 압밀 *후* RVE 편향을 우리는 재 본 적이 없다 — [Xu23] Fig 1B 가 그것을 실측한다**
  (2026-09-11 신설; ⚠ LIB τ · pore 전도 ⇒ **배수 전이 금지, 규율만**).
  µ-XCT 전체 볼륨에서 **모델 크기 서브볼륨 20 개**를 잘라 τ 를 재고 전체값과 비교한 결과(digitized):

  | | uncal | cal | 변화 |
  |---|---|---|---|
  | τ(전체 볼륨) | 1.522 | 2.379 | |
  | τ(서브볼륨 20 평균) | 1.599 ± 0.086 | 2.664 ± 0.31 | |
  | **편향 (서브/전체 − 1)** | **+5.1 %** | **+12.0 %** | **2.4배** |
  | **상대 산포 σ/μ** | **±5.4 %** | **±11.6 %** | **2.1배** |

  ⇒ *"압밀할수록 (a) 작은 RVE 가 수송 저항을 더 과대평가하고 (b) 실현 간 산포가 커진다."*
  우리 RVE 도 같은 크기대(30 × 30 µm 급)이고 **σ 를 재는 시점이 압밀 후**다.
  ⇒ ⬜ **압밀 전/후 서브볼륨 앙상블 대조** — 기존 복셀 출력에서 크롭만 하면 되므로 **새 GPU 런 불요**.
  ★ 이것이 사실이면 우리 **다중시드 앙상블의 필요량이 압밀 후에 더 크다**는 설계 함의가 붙는다.

- **★ F-SB1 · springback 축이 우리에게 없다** (2026-09-11 갱신).  `galvezaranda2024_*` 는 *"숫자 0건"*,
  [Ngandjong21] 은 **압입 언로딩 잔류깊이**(탄성회복 exp ≈16 % · sim ≈25 %)뿐이었다.
  [Xu23] 도 **직접 값은 안 준다**.  ⇒ 그러나 그 CD–porosity 점에서 **함의값**을 꺼낼 수 있다
  (`derived(ours)`, 가정 3 개, ⛔ **값 인용 금지**): 두 조성이 독립적으로 같은 곡선을 내며
  **+0.3 %(CD 15) → +3.5 %(CD 36–42)**.  ⇒ 우리 `--protocol release` 팔의 **첫 비교 표적이자 규모 감각**.
  ⚠ 선결: SR track 2.
  ★ **2026-09-26 보강 — [Zhang26XCT]** (`papers/zhang2026_xct_dem_cathode_calendering_peel_calibration.md`) 는 **같은 DEM 안에서
  가압–제하를 끝까지** 푼다 ⇒ ER = (h_제하 − h_하중)/h₀ **11.3 %(30 MPa) · ≈11.3 %(60) · ≈16.4 %(200)** (`derived(ours)`, 카드 §12 D2)
  — Sangrós 2019 의 ER 10.25 → ~17 % 와 **같은 밴드**.  ⛔ **값 인용 금지**(액체계 LIB · 취성 bond · 탄성 Hertz).
  쓰임새 = `--protocol release` 팔이 **"강체구 + bond 부류가 내는 크기"** 와 견줄 규모 감각.  그리고 회복의 **≈ 절반이 5 MPa 아래**
  (figure-read) ⇒ 제하 팔을 만들 때 **적층압 유지 팔**(P_stack ∈ {0, 5, 10, 50} MPa)을 같이 두는 것이 싸다.
  ★ **2026-10-09 보강 — [Miss26]** (`papers/miss2026_insitu_conductivity_porosity_pressure_compaction.md`) = 이 축의 **첫 ASSB 재료 실측** (정본 전수 검색: 황화물 SE · NMC 펠릿의 가압↔제거 두께는 처음).  다이 안 회복 (Table S2 재계산) SE 1.6 % (300 MPa) · 2.8 % (400) · pc-NMC622 7.9 % (300) · 8.6 % (350) · 다이 밖 (400 뒤, 판독) SE 6.5 % · CAM 1.7 %.  ⛔ 단일상 · Li₅.₅PS₄.₅Cl₁.₅ · 단계 하중.  `--protocol release` 팔의 **첫 실험 표적** — ps45 가설 (a) 산술은 §A 맨 위 블록.
  ★ **2026-11-12 보강 — [Kollenda24]** (`papers/kollenda2024_time_sensitivity_calendered_electrode_springback_storage.md` · Procedia CIRP 130 (2024) 470–478 · 실험 · 계산 없음) = 이 축의 **지연 (보관) 성분** 시계열 — 압연 뒤 하중 없이 청정실 28 일 (0–672 h · 다이얼 게이지 ±1 µm · Ø15 mm n = 15): **흑연 음극 +5.20–6.00 µm** (코팅의 3.3–4.6 % · 24 h 에 83–92 % · 120 °C 진공 건조가 다음 측정에 끝값으로 당김 (+1.6 µm 계단) · 코일째는 ≈2 µm 덜) ↔ **NMC622 양극 (PVDF 1.5 % · 90 °C 압연 · 43 → 30 %) +0.33–0.60 µm** (≤ 0.56 % · 시료가 0 / +1 µm 로 읽힌 게이지 분해능 아래) [판독 · 벡터 좌표 · 카드 산술].  ⛔ 액체 LIB · 압력 (실제 선하중) 없음 · 롤 출구 순간 성분 없음 (그것은 [Diener22]) · NMC622 결정 형태 미인쇄 — **`hong2026_*` L74–75 · L140 의 "다결정 2 차입자라 · 입계 균열로 소산해 무시할 만" 은 원문에 없고 원문 이유는 "입자가 변형 · 파쇄되지 않음"** (p.477) · 양극 ↔ 음극 차이는 활물질 · 바인더 · 롤 온도가 함께 다르다.  쓰임새 = `--protocol release` 팔 결과를 실험 옆에 놓을 때 **해제 뒤 측정 시각 · 구속 · 온도를 결과 전에 등록** (같은 음극이 30 → 33.1 % [카드 산술]) · rate-independent 모델이 못 내는 지연 성분이 단단한 AM 양극에서는 µm 아래였다는 **상한 표지** (값 전이 금지).
  ★ **2026-11-12 보강 — [Morr13]** (`papers/morrissey2013_eepa_elastoplastic_adhesion_dem_iron_ore_fines_thesis.md` · PhD thesis Edinburgh 2013 · EDEM 3D + EEPA · 철광석 미분 · ≤ 120 kPa) = **같은 DEM 안에서 구속 압축 → 판 들어 뺌 → 무구속** 을 매번 푼 매개변수 연구 — 100 kPa 에서 뺀 되돌아옴 Δε = 정점 변형률의 3.6–4.6 % (보정 KPRS · 압축된 높이의 2.0–2.7 % [카드 산술]) · 회복의 40–85 % 가 5 kPa 아래 (100 kPa 에서 40–42 %) · 손잡이별 크기: k₂/k₁ 10 → 50 에서 Δε 0.0087 → 0.0053 · k₁ (G 2.5 → 7.5 MPa) 0.031 → 0.016 · **접선 강성 배수 κ_tm 1 → 0.1 에서 0.018 → 0.050** · 전역 감쇠 0 → 0.75 에서 뺀 뒤 다공도 증가 0.0177 → 0.0106 · 반발 계수는 무관 [판독-벡터 · `digitized.csv`] · 탄성 접착 (JKR) 시험은 정점 변형률의 49–55 % 가 돌아옴 (조건 다름) · 실험 (EPT 몰드 안) 은 ≤ 0.1 mm (≤ 0.2 %) — *"the unloading curves are almost vertical"* (p.118) · 몰드 · 하중을 뺀 뒤 높이 +2–5 % (부록 E · 측정 시점 [미확인]) · 뺄 때 K0 가 ≈ 0.69 까지 오름 (*"locked-in"* 수평 응력 · p.149) · 저자: 5 kPa 아래 탄성 = 몰드 벽 마찰 0 탓 · 줄이려면 k₂ 를 10 배 → 시간 간격 ↓ (p.196) · 제하 가지 위 감쇠 진동이 접촉을 일찍 떼는 수치 함정 (p.176).  ⛔ 철광석 meso · 저응력 · 단일 시드 · 벽 마찰 0 — 값 전이 금지.  쓰임새 = `--protocol release` 팔 결과를 낼 때 **k₂/k₁ · 연화 · 접선 강성 규칙 · 감쇠 · 벽 마찰 · 판 속도를 같이 등록** · '몰드 안 뺌' ↔ '측면 구속 해제 뒤' 를 다른 관측량으로 · 탄성 ↔ 이력 접촉의 되돌아옴 비 (≈ 50 % ↔ ≈ 4 %) 로 어느 꼴인지 먼저 본다.
  ★ **2026-11-12 보강 — [Yano24]** (`papers/yano2024_eepa_binary_mixture_plasticity_compression_dem.md` · J. Soc. Powder Technol. Jpn. 61, 144 · EDEM 3D EEPA · NCM 물성 가상 입자 이원 혼합 · 300 MPa 0.02 s 유지 뒤 제하) = **같은 DEM 안에서 누름 → 유지 → 0 MPa 까지 뺌** + **압축 에너지 분해 (Ee = 제하 곡선 아래 · FW = 위 · 아래 펀치 힘 차 · Ep = 나머지)** 를 관측량으로 쓴 예 — DEM 되돌아온 진변형률 Δε 0.081–0.088 (높이 +8.5–9.2 %, Vp 와 거의 무관) · Ee 2.26 → 1.86 mJ · Ep/Ee 1.16 → 2.43 · FW 몫 26–28 % · 실험 (NCM–Na₂SO₄) Δε 0.028–0.038 (높이 +2.9–3.8 %) 이지만 **잔류 응력 8–34 MPa 가 남은 상태** (Na₂SO₄ ↑ 일수록 큼 · 저자 = 다이 벽 부착) [벡터 판독 · 카드 산술].  ⛔ 모델 물질 · 단분산 · E 절반 · 0 맞춤 — 값 인용 금지 · 쓰임새 = `--protocol release` 팔의 관측량 목록 (특히 FW 와 실험 쪽 잔류 응력 상태 표기).
  ★ **2026-11-12 보강 — [Yano23]** (`papers/yano2023_eepa_bimodal_size_plasticity_compression_dem.md` · Adv. Powder Technol. 34, 104245 · EDEM 3D EEPA · NCM 물성 구 크기 이원 50 / 12.5 µm · 400 MPa 0.02 s 유지 뒤 제하 · 실험 없음) = [Yano24] 의 앞 논문 · 같은 관측량 (S-S · Ee · Ep · FW) — DEM 되돌아온 진변형률 Δε 단분산 0.123 · 0.103 · 0.103 · 0.098 (λp 0 · 0.38 · 0.5 · 0.7 · 높이 +10.3–13.1 %) · 크기 이원 (Vf 0.3) 0.085–0.100 · 펀치 되튐 33–67 µm · ★ **위치를 고정한 0.02 s 유지 동안 작은 입자가 있는 층의 펀치 힘이 6.2 · 12.5 · 15.7 · 25.9 % 빠진다 (단분산 ≤ 0.2 %)** [벡터 판독 · 그림 S7 · 본문은 '400 MPa 로 유지' 라 적음] · 아래 / 위 펀치 최대 힘 비 0.62–0.84 · FW ≈ 압축 일의 10–28 % [카드 산술].  ⛔ 모델 입자 · E 절반 · 0 맞춤 — 값 인용 금지 · 쓰임새 = 우리 `hold` (판 고정 → 이완) 의 같은 부류 외부 사례 · `--protocol release` 팔에서 **유지 구간을 따로 보고** 하는 꼴.
  ★ **2026-12-01 보강 — [Arm74]** (`papers/armstrong1974_elastic_recovery_surface_area_compacted_powders.md` · N.A. Armstrong · R.F. Haines-Nutt, *Powder Technol.* 9 (1974) 287–290 · 실험 · 금형 분말 압축 · 계산 없음) = 이 축에서 쓰는 **'누른 채 ↔ 꺼낸 뒤' 탄성 회복 정의의 원전** (`horst2025_…` 식 (5) 의 ref [23]): 회복률 = 100·(H − H_c)/H_c — H_c = 하중을 건 채 금형 안 높이 · H = 금형에서 꺼낸 압분체를 1 분 뒤 다시 잰 두께 (같은 버니어 · 2 % 미만은 이 방법으로 정량 불가) [인쇄 p.1–2].  압력을 적은 값은 250 MN m⁻² 한 점: phenacetin 8.0 % · 중질 탄산마그네슘 4.3 % · NaCl < 2 % · 전분 과립이면 (압력을 다시 적지 않음) phenacetin 3.6 % · 탄산마그네슘 < 2 % [인쇄 p.3].  회복이 큰 두 재료만 ≈250 MN m⁻² 위에서 질소 흡착 비표면적이 다시 늘고 (저자 해석 = 감압 때 입자가 벌어져 새 면이 열림 · 기공 · 접촉 면적을 직접 잰 것은 아님) 전분을 쓰면 재증가가 없다 [인쇄 p.2–4 · 그림 1–4].
  · 분모가 문헌마다 다르다 [카드 대조]: [Arm74] H_c (누른 채 · 축 높이) · `horst2025_…` 식 (5) V_ID (최소 펀치 간격의 금형 안 **부피** → 꺼낸 뒤 V_OD) = 같은 '누른 채' 분모의 부피판 (꺼낸 뒤 지름까지 늘면 부피 회복이 축 회복보다 크다 [카드 추론]) · 위 [Zhang26XCT] 줄의 ER = 초기 두께 h₀ 분모 (그 카드 §12 D2 · 우리 산술).  ⇒ `--protocol release` 팔은 ① 분모 (누른 채 판 간격) ② 끝 상태 (금형 벽이 남은 채 축력 0 ↔ 벽 없음 = 꺼냄) ③ 잰 시각을 같이 적는다 — 최대 하중 때 판 간격은 H_c 에 대응할 수 있지만 탈압 끝 판 간격은 H 가 아니다 (H 는 꺼낸 시편 자체의 두께 · 판 간격이 높이를 대신하는 것은 두 판이 시편 양끝을 짚을 때뿐).  [Miss26] 의 다이 안 · 다이 밖 두 값과 짝지을 때도 같은 규칙.
  ⛔ 제약 분체 셋 · 압력을 적은 회복 값은 한 점 (R(P) 곡선 · 제하 곡선 없음) · 금형 안 회복과 꺼낸 뒤 회복을 따로 재지 않았다 (두 상태로 만든 값 하나) · '< 2 %' 는 0 이 아니라 측정 하한 · 1 분 = 꺼낸 뒤 시각 → 값 · 순위를 SE · NCM 에 옮기지 않는다 (정의 · 측정 시점만 가져온다).
  ★ **2026-12-24 보강 — [Lee22Heal]** (`papers/lee2022_stack_pressure_crack_healing_binder_sei_graphite_sulfide_anode.md` · ACS Appl. Energy Mater. 5 (2022) 5227–5235 · 실험 · 계산 없음) = 이 축에서 **뺀 뒤의 틈과 다시 누른 뒤의 틈을 단면으로 보인** 자료 — 흑연 68.25 : Li₆PS₅(Cl,Br) 29.25 : NBR 2.5 wt% **음극** 을 400 MPa (1 분 미만) 로 눌렀다 빼면 흑연 경계가 가압 방향과 직각으로 벌어져 있고 (단면 1 µm² 당 열린 틈 길이 0.19 µm · 폭 0.1–0.7 µm), 40 MPa 를 걸고 70 °C 에서 1 · 10 사이클 돌린 셀은 0.07 · 0.02 µm⁻¹ 이다 [판독 · 다섯 그림에 같은 규칙 · 조건마다 그림 한 장 · 규칙을 바꾸면 pristine 의 0.2–0.6 배 · 0–0.25 배].  사이클 전 전셀 분극 저항은 무압 ≈300 ↔ 40 MPa ≈100 Ω [인쇄 p.5231 · 전극 면적 없음].
  · **우리 값과 견주면**: 되돌아옴 % · 기공 · 진밀도가 원문에 없어 랩 표준 (순수 SE 300 MPa 10–13 % · 1.64 g/cm³) · E_eff 1.35 GPa · P_y 138 MPa 옆에 놓을 숫자가 없다.  견줄 것은 **틈이 나는 자리와 방향**이다 — pristine 틈의 약 86 % 가 AM 쪽 경계 (AM|SE 약 70 · AM|AM 약 15 %) 이고 SE 끼리는 7–14 % 다 [판독].  닿으면 붙는 우리 단일 속도장 MPM 은 이 틈을 낼 수 없다 → [Nguyen17] 칸의 "접촉 열림" 가설과 후보 A′-0 (AM 경계에만 접촉 규칙) 쪽에 실험 그림 하나를 더한다.  SE 끼리의 몫은 A′-0 로 내지 못한다 [카드 해석].
  · 쓰임새: `--protocol release` 팔에 **0 까지 뺐다가 적층압으로 다시 누르는 팔**을 P_stack 유지 팔과 따로 둔다 (이 논문의 셀이 겪은 경로 · 적층압은 성형압의 1/10).  관측량 = 잃고 되찾은 AM|SE · AM|AM 접촉과 그 가압 방향 몫.
  ⛔ "뺄 때 벌어졌다" 는 뺀 뒤 단면에서 이끌어 낸 저자의 추론 (*"It is believed"* p.5229 · 누른 채 자료 없음 · 성형압 하나) · 셀을 부러뜨리고 이온 밀링한 뒤의 관찰이라 시료 준비 몫이 남는다 (Fig. S2 에서 양극과 아래 판 사이가 시편에 따라 0–29 µm 벌어져 있다 [판독]) · 흑연은 충전 때 부풀고 NCM 은 단단하며 충전 때 줄어든다 → 틈 폭 · Ω · "40 MPa 면 회복" 을 양극에 옮기지 않는다.

- **★★★ F-DL1 · 미세구조 surrogate 를 학습할 때 *어떤 오차를 최소화하는가* 가 물리를 결정한다 —
  [Vijay25] 가 그 실패를 실측으로 보여준다** (2026-09-11 신설,
  `papers/vijay2025_hybrid_cgmd_dl_slurry_microstructure.md`; ⚠ 액체계 LIB + ASSB **슬러리 한정** —
  **형태·기전·규율만 전이, 값 전이 전면 금지**)
  - **문헌이 한 것**: CGMD 슬러리 궤적 20 프레임 중 앞 10 프레임을 입력으로 **평형 프레임의 입자좌표**를
    예측하는 앙상블 신경망(CNN×2 + MLP×2).  손실 = **정규화 위치 MeanAE** 한 개.
    성적 MeanAE **0.017**(NMC-111 test) / **0.018**(LFP) / **0.020**(ASSB).
  - ★★ **그런데 구조로 재면 뒤집힌다** — RDF 를 **Fréchet 거리(FD, 낮을수록 유사)** 로 비교하면,
    **trivial baseline(frame-10 좌표를 외삽 부피로 아핀 스케일링)** 에게 **AM–AM 에서 진다**:
    | chemistry | AM–AM · norm(trivial) | AM–AM · **DL** | 판정 |
    |---|---|---|---|
    | NMC-111 (학습 chemistry) | 0.256 | **0.209** | DL 승 |
    | LFP (전이) | **0.194** | 0.233 | **DL 패** |
    | **ASSB (전이, 우리 족)** | **0.314** | **0.564** | **DL 패 · 1.80배** |
    반면 **전체 입자**와 **CBSA–CBSA** 에서는 9칸 중 전부 DL 이 이긴다.
  - ★ **기전(저자 진술 + 우리 해석)**: *"CBSA 입자는 수가 많아 전체 분포를 지배한다"* (§3.2.3).
    ⇒ **전역 위치-MAE 를 최소화하면 개수가 많은 상이 손실을 먹고, 소수·대형 상(AM)의 상관은
    학습신호에서 사라진다.**  그런데 패킹·퍼콜레이션·전달을 정하는 것은 **바로 그 AM 상관**이다.
  - ★★★ **그들 Fig 6 을 직접 열어 보면 표보다 센 사실이 나온다** (`figure-read`, 카드 §5-4):
    **예측(파랑)과 trivial 아핀-스케일(빨강) RDF 가 9/9 패널에서 겹치고, 둘 다 1st 배위껍질 너머에서
    타깃(초록)과 *반위상*이다.**  🧮 DL 이 줄인 격차는 **남은 Fréchet 의 ≤ 9 %**
    (NMC 0.514→0.471 = 8.4 % · LFP 0.570→0.550 = 3.5 % · ASSB 0.439→0.403 = 8.2 %).
    ⇒ 정확한 서술은 *"DL 이 이겼다"* 가 아니라 **"DL 과 trivial 이 같은 답을 냈고 둘 다 타깃에서 멀다"**
    = **DL 은 구조 완화가 아니라 아핀 축소를 재현했다.**
  - ★★ **어긋남의 형태가 특정된다 — 중거리 껍질이 ~10–15 % 부풀어 있다**: 1st peak 는 위치(r ≈ 2.5 µm)와
    높이(≈2.05)가 정확히 맞는데 2nd 이후 껍질 간격이 **2.2 µm(예측) vs 1.9–2.0 µm(타깃)**.
    ★ **이 부호가 그들 porosity 결과와 일치한다** — hybrid 가 5/5 압축도에서 **더 높은 porosity**(덜 조밀).
    ⇒ **"접촉거리는 맞고 메소 구조가 덜 조밀하다"** 가 이 surrogate 의 실패 서명이고,
    **그것이 정확히 우리 σ·퍼콜레이션이 사는 스케일**이다.
  - ⚠ **평형화 1스텝은 이 어긋남을 못 고친다** (그들 Fig 7a: Before/After 육안 구분 불가, 둘 다 반위상)
    ⇒ "평형화를 붙이면 된다" 는 해결책이 **아니다**.  겹침만 풀린다.
  - ⚠ **반대 방향 정정 (양방향 정확성)**: LFP 전이 실패(부피 39 %)는 **신경망 탓이 아니다** —
    그들 Fig 4d 잔차 띠 기울기 **+0.127** = 선형 부피오차 **11.3 %** = `(1.18/1.71)^(1/3)` 와 닫힌다
    ⇒ 옆에 붙은 **2-파라미터 해석식** `f(t)=a+b·t^(−1/6)` 하나가 100 % 원인.
    **우리 교훈**: 좌표만 예측하고 **부피/두께를 별도 식에 맡기면 거기서 깨진다** —
    우리 규율 *"porosity 를 회귀로 예측하지 말고 `ε = C − φ_SE − φ_AM` 로 계산하라"* 의 독립 사례.
  - ★★ **우리 쪽 노출 크기 — 그들보다 크다**: real_14 침대의 개수비는 **SE 32,832 vs AM 457 ≈ 72:1**
    (`docs/data/real14_se_scaffold.csv` · `real14_am_scaffold.csv`).  ⇒ 5-phase **Phase 4**
    (예측 수치 → 2D/3D 미세구조 합성, `extract_2d_microstructure.py synthesize_microstructure`)에서
    **같은 함정이 더 심한 형태로** 기다린다.
  - ⬜ **흡수할 게이트 (미구현)**: 합성·예측 구조는 **(a) AM–AM · (b) SE–SE · (c) AM–SE RDF 를 *따로*
    재고 셋 다 trivial baseline(아핀 스케일 / RSA 재배치)을 이겨야** 채택.  우리에겐 전달 게이트가
    추가로 붙는다 — **배위수 Z · f_perc · σ_ion** 이 같이 통과해야 한다.
    도구는 numpy 만으로 가능(RDF + 이산 Fréchet).
  - ⬜ **흡수할 게이트 2 — 겹침(overlap) 선검사**: [Vijay25] 는 예측 좌표를 그대로 NEMD 에 넣으면
    **입자 손실**이 나서 **CGMD 평형화 1스텝이 필수**였다고 적는다(§3.3, Fig 7a).  우리 대응물:
    합성 구조를 `network_conductivity.py` / STEP3 에 넣으면 겹침이 **Holm 접촉반경 r_c** 와
    **ε_sphere** 를 *동시에* 오염시킨다 ⇒ **겹침 분포 검사가 선행돼야 한다.**
  - 🧮 `derived(ours)` + `figure-read` **왜 그렇게 되나 — 오차 크기가 접촉거리 급이다**:
    그들 Fig 4 의 parity 축이 **비정규화**이고 NMC-111 좌표가 **±50 ⇒ 스팬 100 µm** 다
    (부피 1.63e5 µm³ 와 합치면 상자는 정육면체가 아니라 **≈100×100×16 µm 슬래브**).
    ⇒ train/val MeanAE 0.010 → **1.0 µm** 인데 이것이 SI Table S2 의 **명시적 비정규화** CV MeanAE
    **0.991–0.998 µm** 와 **1 % 안에서 일치**한다(✔ 스팬 추정 검증).  ⇒ **test 0.017 → ≈ 1.7 µm**,
    그리고 그들 RDF **1st peak(최근접 접촉거리) ≈ 2.5 µm** 이므로 **위치오차 = 접촉거리의 ≈68 %**.
    ⚠ **우리 교훈 — parity plot 이 이것을 숨긴다**: 동적 범위를 상자 전체(±50 µm)로 잡으면
    ±1.7 µm 잔차 띠는 "거의 완벽"해 보인다.  **우리 predictor 의 parity/R² 패널에도 같은 경고가 필요하다**
    (범위를 물리 스케일 — 입자 지름·접촉거리 — 로 나눠 같이 보고할 것).
  - ⚠ **그들 MSE 열은 쓸 수 없다** — [0,1] 정규화면 `e² ≤ |e|` 이라 **MSE ≤ MeanAE** 여야 하는데
    보고값은 **11–22배 크다**.  ⇒ "큰 오차를 드러내려" 넣은 지표가 무의미해져 **꼬리가 미정량**이다.
    **우리 교훈**: surrogate 를 보고할 때 평균이 아니라 **꼬리를 묶어라** — 접촉망은 입자 하나가
    엉뚱한 곳에 놓이면 **위상(topology)이 바뀐다** ⇒ `P(|Δr| > r_particle)` 같은 분위수 지표가 필요.

- **★★ F-DL2 · "가속 배수"는 *분모를 적지 않으면* 보고하지 않는다 — [Vijay25] 가 반례**
  (2026-09-11 신설)
  - 그 논문은 초록·서론·결론에서 "accelerate" 를 반복하지만 **배수를 한 번도 쓰지 않는다.**
  - 🧮 `derived(ours)` 상한: 슬러리 CGMD **9 h** 중 앞 10/20 프레임만 물리 ⇒ 그 단계 **≤ 2.0×**.
    사슬 전체는 **슬러리 9 h + 건조 24–36 h + 압연 6 h = 39–51 h** 이므로 4.5 h 절감 = **≈ 1.10–1.13×**.
    그나마 **NEMD 전 평형화 1스텝**과 **미보고 학습·추론 시간**을 빼기 전 값이다.
  - ⇒ **우리 규약**: **RNM vs FEM 32–98×**([Bazzoun26]) · **STEP4 AMG 래치 15–34 % 절감** ·
    **TabPFN 3,000–5,140×**([Hollmann25]) 처럼 배수를 인용할 때는 반드시 **① 분모(무엇 대비)
    ② 포함범위(한 단계인가 사슬 전체인가) ③ 잔여 물리비용**을 같이 적는다.
  - ⚠ 그리고 **그들이 스스로 지목한 병목(FF 파라미터화)은 이 논문이 줄이지 못한다** — chemistry 를
    바꾸면 FF 를 다시 맞춰야 하고, 저자도 *미래과제*로만 적는다.

- **★ F-DL3 · 상류(슬러리·건조) 사슬은 여전히 우리에게 없다 — 그리고 [Vijay25] 는 그 구멍을 안 메운다**
  - 이 논문은 상류 구멍 **위에 또 한 층(surrogate)** 을 얹은 것이고, 상류 물리 자체는 전부
    ref [36] `alabdali2023_cgmd_wet_manufacturing_ssb_cathode` / ref [35] `ngandjong2021_dem_calendering_digital_twin`
    소유다.  ⇒ 우리가 그 축으로 갈 이유가 생긴다면 **진입점은 [Alabdali23] 이지 이 논문이 아니다.**
  - ✅ **digest 완료 2026-09-11**: ref [28] Galvez-Aranda 2024 (*Adv. Energy Mater.* 14, 2400376)
    → `papers/galvezaranda2024_time_dependent_dl_calendering_microstructure.md`.  지목은 옳았다 —
    **그쪽은 압연(압밀) 단계 자체를 다루므로 우리 STEP1/STEP2 와 같은 칸**이다.  아래 **F-DL4** 로 분리 등재.

- **★★ F-DL4 · 압밀의 *시간축* 을 배우는 surrogate 가 우리에게 없다 — [Galvez24] 가 그 자리를 점유,
  단 우리 쪽 선결조건이 먼저다** (2026-09-11 신설,
  `papers/galvezaranda2024_time_dependent_dl_calendering_microstructure.md`)
  - **문헌이 하는 것**: 압연 DEM 궤적(35 런·855 프레임)을 0.4 µm 복셀 76×76×125 로 바꾸고
    **직전 3 프레임 → 다음 프레임**을 1D-CNN 으로 배워 **압연 전 구간 + spring-back** 을 낸다.
    **15 s/step vs DEM ≈47 min/step = 188×**, 손익분기 `derived(ours)` **583 step = 3.4 전극-스윕**.
  - ★★ **[Vijay25] 인용문 검증 결과 (이 축의 핵심)**: *"접촉면적·porosity·확산도·springback 을 훨씬 싸게
    예측"* 은 **방향만 맞다**.  DL 출력은 **복셀 격자 하나**뿐이고 — **porosity ✅ 3.45 %** ·
    **접촉면적 ⚠ 최대 16.76 %(최악)** · **확산도 ⚠⚠ GeoDict FV 솔브를 따로 돌려야 함(비용 미보고)** ·
    **springback ⛔ 숫자 0건**.
  - ★★ **우리에게 가장 값진 구조적 결과 = 정확도의 *이원성*** (Table S1 산술로 복원):
    flatten 512 → **dense 150** → dense 722,000 ⇒ **3D 미세구조 전체가 150 실수에서 복호(4,813:1)**.
    그 결과 **벌크(porosity·τ) 3–5 % vs 계면(상-경계 접촉면적) 10–17 %**.
    ⇒ ⚠⚠ **우리가 재는 양(Tabor/Stage-E 접촉면적 · coverage · Holm 협착)은 전부 계면 쪽**이므로
    **같은 아키텍처를 우리 축에 쓰면 가장 크게 틀리는 자리에 정확히 맞는다.**
  - ★ **우리에게 없는 축 하나를 정량화해 준다 — springback** (`derived(ours)`, Fig 5b/6a/6c 디지타이즈):
    **CD 25/35/45 % → 4.8 / 7.6 / 10.1 %p**, 압축두께 대비 회복 **6.3 → 11.5 → 17.7 %** = **단조 증가**.
    ⚠ 액체계 LIB·CBD 점탄성 지배(`hong2026_cbd_viscoelasticity_springback`) ⇒ **값 전이 금지, 부호·곡률만.**
    우리 `--protocol hold` 는 정지 후 고정이라 이 축을 **원리적으로 못 낸다** → `--protocol release` 팔 필요.
  - ⚠⚠ **우리 쪽 선결조건 (이것이 F-DL4 를 지금 못 여는 이유)**: 우리 MPM scaffold 의 **정착 porosity 가
    플래튼 *정지 시점*의 함수**다 (`--sub` 40/80/160 → 14.38 / 12.76 / **11.08 %**, 미수렴;
    sub=80 궤적 frame 15 가 정확히 앵커값 15.93 %).  `docs/mpm_platen_kinematic_stop_defect.md` rev6 §31 ·
    `docs/reviews/fam_platen_prereg_20260812.md` §11-1 (CL-04, 준정적 ε_sphere **1.13 %** = 14.5 %p 과압축).
    ⇒ ★ **그 축이 닫히기 전에 시간-surrogate 를 학습시키면 물리가 아니라 "우리 플래튼이 몇 번째 프레임에서
    멈추나" 를 배운다 — 그리고 [Galvez24] 처럼 프레임별 지표로 검증하면 그 인공물이 완벽한 R² 로 재현되어
    보이기까지 한다.**  (SR 트랙 2 종결 후 착수.)
  - ⚠ **문헌 쪽 선결조건도 있다 — 추론 프로토콜에 대해 그림 두 장이 다른 말을 한다**:
    **Fig 3 의 출력 상자는 rollout 을 명시**한다(`Input: s₁ s₂ s₃ CD %` → `Output: μStructure (s₄ → s_m)`).
    그런데 **Fig 5c 의 R² 는 92.2 로 떨어졌다가 프레임 9 에 정확히 100 으로 복귀**하고 Fig 6b 도
    87.2 → 99.5 로 복귀한다 — **자기회귀는 보통 오차가 단조 누적된다.**  두 읽기: (a) 실제 채점이
    **one-step-ahead(teacher-forced)** 였다 ⇒ **DEM 을 어차피 돌려야 하므로 188× 의 surrogate 해석이
    무너진다**, (b) 진짜 rollout 인데 **입력의 1/4 을 차지하는 CD 상수가 자기보정 통로를 준다**.
    **Methods 에 한 줄도 없다.**  ⇒ 우리가 따라 할 때는 **rollout / teacher-forcing 을 명시하고 둘 다
    보고**하고, **rollout R² 의 프레임 단조성**을 1번 그림으로 낸다.
    ★★ **갱신 2026-09-11 — 읽기 (a) 가 강화됐다 (단, 단정은 아니다)**: 자매편
    `papers/galvezaranda2025_paml_vgg16_dem_slurry_drying.md`(**F-DL5**) 는 **명백한 free-running rollout**
    이고(본문 + **Fig 3 색 부호**: 검은 원 = DEM 참값 **1–4 넷뿐**), **그 rollout 의 R² 는 단조 붕괴한다**.
    ⇒ **같은 1저자·같은 그룹의 rollout 서명을 실측으로 확보**했고, 여기 Fig 5c 의 *"프레임 9 에 정확히
    100 복귀"* 는 **그 서명과 정반대 모양**이다.  ⚠ 다른 논문·다른 조건화(CD 상수)이므로 **teacher-forced 라고
    단정하지 않는다** — 인용 시 *"자매 rollout 서명과 어긋남"* 을 반드시 함께 적는다.
  - ★ **surrogate 설계 교훈 하나 더 — 조건화가 거칠다**: CD 는 **722,000-길이 상수 배열**로 broadcast 되어
    **프레임 한 칸을 통째로 차지**한다(`derived(ours)`: 커널 3 · 출력길이 2 ⇒ 입력 길이 4 = 3 lag + CD).
    ⇒ 입력의 **1/4 이 상수**이고 1층 파라미터의 **1/4(≈138 M)이 그 상수에 붙는다.**
    우리가 조건(압력·조성)을 붙일 때는 **FiLM/embedding 같은 경로**를 쓰고 이 낭비를 답습하지 않는다.
  - ★ **trivial baseline 규율의 두 번째 실측 사례** (`derived(ours)`, micro IV 완전 hold-out n=7):
    **porosity 는 "다른 전극들의 같은 CD 평균" 이라는 3 초짜리 기준선이 DL 을 이긴다 (4.01 vs 4.18 %)** —
    DL 이 그 전극의 실제 프레임을 lag 로 **보고도** 진다.  ⚠ **반대 방향도 기록**: 확산도·τ 는 DL 압승
    (7.17 vs 30.32 % · 5.85 vs 13.79 %) — CD 20→30 % 의 퍼콜레이션성 붕괴는 **미세구조를 봐야만** 맞힌다.
    ⇒ **양을 명시하지 않고 "DL 이 잘한다/못한다" 를 말하면 둘 다 틀린다.**
  - ★ **복셀 규약 지뢰의 외부 사례** (우리가 이미 두 번 밟은 것): 그들의 **복셀 라벨 porosity 가 자기
    Table S2 와 프레임 0 에서 8.5 %p, 완화 상태에서 16.4 %p(7배) 어긋나고**, **AM 복셀이 −22.3 % 사라졌다
    되돌아온다**(= ε_union 서명).  우리 `MPM관례 − ε_sphere = 1.251 %p` (CLAUDE.md 2026-08-12) ·
    STEP3 SDCP **표현부피 18.1배 변동**(CL-25)의 **같은 병, 더 큰 크기**.
    ⇒ ⬜ **매니페스트 키 `porosity_convention: {sphere_sum|union|voxel_label}` 강제** 제안.
  - ⛔ **전이 금지**: 액체계 LIB(porosity 19–31 % = GOOD) · **압력 축 0건**(CD = 두께감소율 % ⇒ Heckel·P_y
    와 원리적으로 안 겹침; 압력이 필요하면 진입점은 `ngandjong2021` 의 0–160 MPa) · **DEM 물성 0건**
    (ref [36] Xu 2023 JPS 554, 232294 로 미룸) · **실험 신규 0건**(검증 전체가 DEM 대비) ·
    σ 삼중항 0 · 소성 형상변화 0 · seed/오차막대 0 · 데이터·코드 비공개.

- **★★★ F-DL5 · 압밀·건조 궤적의 *시간축* 을 ML 로 접는 올바른 형태는 surrogate 가 아니라 **predictor–corrector**
  다 — [Galvez25] 가 그 원형을 주고, 동시에 세 개의 분모를 우리에게 물려준다** (2026-09-11 신설,
  `papers/galvezaranda2025_paml_vgg16_dem_slurry_drying.md`;
  ★ **F-DL4([Galvez24] 압연) 의 자매편** — 두 카드는 같은 1저자·같은 그룹·같은 사슬이다)
  - **문헌이 하는 것**: 건조 DEM 궤적에서 **프레임 한 칸(1,500,000 step = 75 µs)을 per-particle
    VGG16→Conv1D(23.80 M)가 통째로 건너뛰고**, 그 pseudo-구조에 **nDEM(5,000–10,000) 진짜 DEM step** 을 걸어
    겹침을 푼다.  TF 5→21 을 **자기출력을 다시 먹이며(rollout)** 반복.  **34.2 → 2.4 min/TF = 14.25×.**
  - ★★★ **F-DL4 가 남긴 미해결 ②(rollout vs teacher-forcing)가 여기서 *확정* 됐다 — 단 자매편 쪽은 오히려 나빠진다**:
    이쪽은 **명백한 free-running rollout** 이다 (본문 *"the DL is fed using the following 4 microstructures
    (TF = 2, 3, 4, and **5**)"* + **Fig 3 색 부호**: 검은 원 = DEM 참값은 **1–4 넷뿐**, 5\*→21 전부 회색).
    그리고 **그 rollout 의 R² 는 단조 붕괴한다**(nDEM=0 팔: 0.83 → TF16–19 에서 ≈0.0).
    ⇒ ★ **"같은 그룹의 rollout 구현이 어떻게 생겼는지" 의 실측 서명을 확보**했고,
    **[Galvez24] Fig 5c 의 "92.2 → 프레임 9 에 정확히 100 복귀" 는 그것과 정반대 모양**이다.
    ⚠ **그렇다고 [Galvez24] 가 teacher-forced 라고 단정하지 않는다**(다른 논문·다른 조건화, CD 상수 자기보정 통로가 실재).
    ⇒ **F-DL4 의 두 읽기 중 (a) 가 강화됐다** — 인용 시 *"자매편 rollout 서명과 어긋남"* 을 함께 적는다.
  - ★★ **우리에게 값진 것은 결과가 아니라 *분해* 다** (🧮 `derived(ours)`, 전부 논문의 stated 수치 위 산술):
    **궤적의 99.3–99.7 % 를 ML 이 건너뛰는데, 남은 0.33 % 의 진짜 DEM 이 porosity 오차의 81–96 % 를 제거한다**
    (nDEM 0→5000: 59.7→3.9 · 56.6→3.4 · 41.7→7.8 · 60.5→2.4 %).
    ⇒ ★ **구조를 만드는 것은 ML 이 아니라 물리 투영자다. ML 은 거친 drift 만 공급한다.**
    ⇒ **우리 STEP1/STEP2 에 붙일 1안은 ML potential(힘 계산 대체)이 아니라 이 predictor–corrector 다** — 위험이 훨씬 낮다.
  - ★★★ **그러나 우리 버전의 축은 TF 가 아니라 `wallP` 여야 한다** (이 항목의 가장 중요한 설계 결정):
    이 논문은 **시간 프레임**으로 색인한다.  우리 압밀은 **플래튼 정지 프레임이 물리가 아니다** —
    `--sub` 40/80/160 → **14.38 / 12.76 / 11.08 %**, 미수렴이고 sub=80 의 **frame 15 가 정확히 앵커 15.93 %** 다
    (`docs/mpm_platen_kinematic_stop_defect.md` rev6 §31 · `docs/reviews/fam_platen_prereg_20260812.md` §11-1 · **CL-04**).
    ⇒ ⚠⚠ **프레임 단위로 학습·검증하면 surrogate 는 "우리 플래튼이 몇 번째 프레임에서 멈추나" 를 물리로 착각해 배우고,
    프레임별 R² 는 그 인공물을 완벽하게 재현해 보인다.**  `wallP` 로 색인하면 (a) 정지-프레임 인공물을 안 배우고
    (b) 실험 BC(300 MPa 정압)와 직접 닿고 (c) Heckel 축과 바로 겹친다.  **선결: SR 트랙 2 종결.**
  - ★★ **가속 배수의 세 번째 분모 — "시드 프레임"** (F-DL2 규약의 확장):
    4-lag 윈도가 **TF1→TF4 를 pure DEM 으로 먼저 요구**한다 = **102.6 min = 전체 684 min 의 15.0 %**.
    ⇒ 🧮 **정직 end-to-end 4.77×** (논문식 14.25× 가 아니다) · 🧮 **Amdahl 천장 6.67×**
    (surrogate 가 **공짜여도** 못 넘는다).  ⇒ **우리 설계에서는 "시드 프레임 수 = 가속 천장" 이다** —
    lag 를 줄이거나 시드를 싼 초기화로 바꿔야 한다.
    🧮 **손익분기 ≈ 13.9 런**(학습셋 11 런의 **1.27배**) · 학습+시험 참값까지면 **24.0 런** · 학습데이터 생성 **125.4 h**.
    ⚠ **초록(615→36 = 17.1×)이 본문(684→48 = 14.25×)과 안 맞는다** ⇒ **본문 값만 인용.**
    ⇒ **규약 갱신**: 배수 보고 3종 세트 = **① step 단위 ② end-to-end(시드 포함) ③ 손익분기 런 수.**
  - ★ **구현 병목이 물리가 아니라 I/O 다** (우리가 곧 밟을 자리): 🧮 (5000,2.1)·(7000,2.4)·(10000,2.85) 선형적합 =
    **9.00 ms/step + 0.75 min/TF 고정비**, pure DEM 은 **1.368 ms/step** ⇒ **hybrid 안의 DEM step 이 6.6× 비싸다.**
    ⇒ **LIGGGHTS 를 프로세스로 재시작하지 말고 in-memory 로 유지**(라이브러리 모드 / `run … pre no post no`).
  - ⚠⚠ **trivial baseline 규율의 세 번째 사례 — 이번엔 0 개다**: 논문의 유일한 대조 `nDEM = 0` 은
    **기준선이 아니라 자기 모델의 고장난 팔**이다(구조 없는 기체).  *"고장난 나를 고친 나"* 는 ablation 이지 baseline 이 아니다.
    우리가 **B1 persistence · B2 등속외삽(`x=2x₄−x₃`, DL 보다 *적은* 정보) · B3 1-파라미터 affine 붕괴** 를 명세했으나
    **프레임별 좌표 미공개로 판정 불가** — 그러나 "0.33 % 물리가 81–96 % 를 고친다" 는 **셋 중 하나가 23.8 M CNN 과
    비슷하게 동작할 가능성**을 실질적으로 높인다.
    ★ **균형**: 🧮 **B4 = 등-예산 pure DEM** 은 48 min 으로 **1.40 프레임**밖에 못 산다 ⇒ *"짧게 돌린 DEM"* 은 대안이 **아니다**.
    ⇒ **하이브리드가 필요한가 = 예(증명됨). 그 안에 23.8 M CNN 이 필요한가 = 미증명.**
  - ⚠⚠ **점-오차가 구조를 숨기는 세 번째 형태 — 이번엔 R² 의 *분모* 다**:
    R² 는 **RDF 위**에서 `r∈[0,4] µm`, `Δr=0.01` = **400 bin**.  🧮 참값 RDF 는 `r ≲ 0.88 µm` 에서 **정확히 0**
    ⇒ **88/400 = 22 % 의 bin 이 "겹치지만 않으면 맞는" 칸**이고 **DEM 투영자를 통과한 모든 팔이 그것을 정의상 전부 얻는다.**
    거기에 **TF 1–4 의 R² 가 정확히 1.000**(= DEM 참값 시드 = 자유점수, 21 점 중 19 %) 이 얹힌다.
    ⇒ ★ **"pure DL vs DL+DEM" 의 R² 격차는 주로 *겹쳤는가* 를 재고 있다** — 건조 궤적이 맞는가가 아니다.
    (= [Galvez24] 의 *"전극 위 빈 공간 라벨이 R² 분모에 들어간다"* 와 **같은 병, 다른 매체**.)
  - ⚠ **MAE 단위 미기재 = 1,000 배 갈린다** (`vijay2025` §10-D 함정의 **세 논문 연속 재발**):
    수렴 MAE ≈ 0.105.  🧮 원시 µm 읽기(0.105 µm = 복셀의 1/4)는 **Fig 5a 의 기체 같은 RDF 와 모순**;
    min-max 읽기(**x·y 3.19 · z 5.21 µm = 최근접거리 1.45 µm 의 2.2–3.6배**)만 자기일관.
    ⇒ **DL 은 입자 수준 구조 정보를 사실상 0 만큼 공급**한다.
    ⇒ ⬜ **매니페스트 키 `loss_units: {raw_um|minmax_box|zscore}`** 제안 (F-DL4 의 `porosity_convention` 과 한 쌍).
  - ⚠ **`porosity_convention` 키 제안의 두 번째 교보재**: 라벨이 **0/1/2 세 개뿐**이고
    [Galvez24] 의 **`4 = void` 가 없는데** *"normalizing to the **total** number of voxels"* 다.
    상자는 30.4×30.4×**49.6 µm** 라 건조 후 헤드룸이 **pore 로 계상**되거나 crop 규칙이 **두께를 인코딩**한다.
    ⚠ **절대 porosity/밀도/τ 값이 논문 전체에 단 하나도 없어**(오직 % 오차) 역추정도 불가 ⇒ **이 축은 규약이 닫혀 있지 않다.**
  - ⚠ **"물리 예산 노브"는 단조가 아니다**: 🧮 porosity 는 **8/8 침대에서 nDEM 5000→10000 단조개선 0 건**,
    6/8 은 오히려 나빠지는데(10000 이 5000 보다) 본문은 *"In all cases … good decrease"* 라고 쓴다.
    ⇒ **우리가 nDEM 류 노브를 둘 때 단조성을 *가정하지 말고 측정* 한다.**
  - ⚠⚠ **외삽(94/6) 결과는 인용 금지**: **Fig 8 의 32 칸 중 23 칸(72 %)이 Fig 6(96/4)의 행 치환 복사본**이고
    **치환 규칙(I←III·II←I·III←II)이 두 패널에 똑같이** 걸려 있다 ⇒ 그림 제작 복사-붙여넣기 오류.
    ★ 본문 96/4 서술은 Fig 6 과 네 줄 모두 일치하는데 **94/6 서술은 Fig 8 수치를 하나도 인용하지 않는다** ⇒ 오염은 Fig 8 쪽.
    **살아남는 외삽 증거 = RDF R², 그리고 그것은 0.9+ → ≈0.8 로 열화한다.**
  - ⛔ **전이 금지 (F-DL4 와 같은 목록 + 둘)**: 액체계 LIB(NMC111 96/2/2 + 용매) ·
    **압력 축 0건 — `MPa`·`stress`·`pressure` 전수 0회, 공정 축은 시간 프레임(75 µs)뿐** ⇒
    ★★ **이로써 이 사슬 3편(슬러리 [Vijay25] · 건조 [Galvez25] · 압연 [Galvez24]) 어느 것도 MPa 를 들지 않는 것이 확정**
    — 우리 300 MPa · Heckel `P_y = 138 MPa` 로의 전이점은 **여전히 0 개**이고, 압력이 필요하면 진입점은
    `ngandjong2021_dem_calendering_digital_twin`(0–160 MPa) 또는 **ref [33] Xu 2023** 이다 ·
    **DEM 물성 0 줄** · **건조 물리 0 줄**(용매·bead 수축·응집 램프 어느 것도 미기재; 총 모사시간 **1.5 ms** ↔
    실제 대류건조 수십 초–수 분, **매핑 없음** ⇒ TF 를 공정 시간으로 읽지 말 것) ·
    **실험 신규 0건**(ref [33] 상속, 그 숫자는 재인용조차 안 됨) · **계면량 0**(coverage·Z·접촉면적 미측정) ·
    σ 삼중항 0 · 소성 0 · seed/앙상블/오차막대 0 · 데이터·코드 비공개.
  - ★ **아키텍처에서 우리가 지금 결정해야 할 것 2개**: ① 이 모델은 **per-particle** 이고 이웃 좌표를 **안 본다**
    (C_AM·C_CBD 두 스칼라뿐) — 우리 침대는 **AM 골격 하중차폐**(overlap 1.75 % vs 순수 SE 11–12 %)가 지배하므로
    **상별 Z 쌍 + 국소 φ 를 특징에 반드시 넣는다**; ② 출력이 **(x,y,z) 3개뿐이라 `r` 을 얼린다** —
    우리 A10 사이클 축(**±6 % 반경 진동**)이나 MPM 형상변화를 다루려면 **출력 차원에 반경/형상을 포함해야 한다.**
    ★ 그리고 **길이-1 conv 9 개(4.82 M = 20.3 %) · 항등 max-pool 3 개** 라는 구조 낭비가
    **[Galvez24] 와 똑같이** 나타난다 ⇒ *"VGG16 을 가져왔다"* 는 정당화를 **답습하지 않는다.**


- **★★★ F-P3 · PTFE 피브릴의 *계층(두 자릿수 분포)* 이 우리에게 없다 — [Matthews24] 가 그 구멍을 정량화**
  (2026-09-04 신설, `papers/matthews2024_ptfe_nanofibril_network.md`;
  ⚠ 액체계 LIB — **형태·기전만 전이, 성능값 전이 금지**)
  - **문헌이 보는 것**: 건식 PTFE 는 **primary(Ø 수 µm · L 100s µm) → secondary → 최미세(Ø 수십 nm 이하)**
    의 **계층 web** 이다 (초록·§3.1·결론; Fig 2A 는 **Ø<1 µm · L>50 µm · NMC 수십 개 span**).
    ⇒ **지름이 ≈100× (두 자릿수) 스팬한다.**
    ⚠ **분포도·히스토그램·측정 n·평균±sd·이미지 분석 절차는 전무** — 이 논문은 **구간만** 준다.
  - **우리가 하는 것**: `additives.py` `PTFE_D, PTFE_L = 0.25, 40.0` **단일 개체군**.
    등체적 인발(`vol_conserve`, d ∝ √(V/L), `vol_cv=0.6`·`L_cv=0.4`) 로 실효 CV(d) ≈ 0.36 ⇒ **약 4× 스팬**.
    ★ **즉 100× 를 4× 로 접었고, 접은 자리가 하필 관측 인구가 가장 희박한 중간이다.**
  - 🧮 **DERIVED — 그 접힘의 크기** (레시피 `AM:SE:VGCF:PTFE=80:18:1:1`, RVE 50×50×33 µm → PTFE **1,226 µm³**):
    | 표현 | 객체 1개 부피 | **객체 수** | vox 0.15 µm 대비 |
    |---|---|---|---|
    | Matthews primary (Ø2 µm × L300 µm) | 942 µm³ | **≈1.3** | 13.3 vox = 해상됨 |
    | **우리 현행** (Ø0.25 × L40) | 1.963 µm³ | **624** | 1.67 vox = 경계 |
    | Matthews finest (Ø30 nm × L5 µm) | 3.53e-3 µm³ | **≈347,000** | 0.2 vox = **5× 미해상** |
    ⇒ **객체 수가 5.4 자릿수를 스팬**하고 우리 624 는 그 **로그 중앙**(log₁₀ 0.11 / **2.80** / 5.54).
  - ★★ **구멍 ①: Matthews 의 primary 는 우리 RVE 에 안 들어간다.**  길이 **100s µm** 가 상자 **50 µm** 를
    2–10배 넘고, **한 가닥이 1 wt% PTFE 부피를 통째로 소진**한다(n≈1.3).
    ⇒ 우리 침대의 PTFE 인구는 물리적으로 **secondary/tertiary 조각 표본**으로 읽어야 하고,
    primary 는 "인구"가 아니라 **주기경계를 관통하는 한 가닥**으로 표현돼야 한다.  **미구현.**
  - ★★ **구멍 ②: 미세 절반은 격자로 안 닫힌다 — TB 급.**  `step3_sigma.py` 구-스탬프 게이트 `d/vox ≥ 2` 기준
    finest(30 nm) 해상에 **vox ≤ 0.015 µm** 필요 → 🧮 `dof ∝ vox⁻³` 외삽(실측 0.115 → 35.6 GB,
    투영 0.10 → 54 GB)으로 **≈16 TB**.  ⇒ **"더 조이면 된다"가 답이 아니다.**
    **`koo2026` SWCNT sheath 에 내린 판정과 같은 부류 — 표현(representation) 문제이지 해상도 문제가 아니다.**
  - ★★ **구멍 ③: 표현부피 오차의 *부호가 지름에 따라 뒤집힌다* (CL-25 의 PTFE 판).**
    1셀 폭 centerline 스탬프의 단위길이 단면비 = `vox²/(πd²/4)`:
    **30 nm → ≈32× 과대**(점간격 0.7·dx 규약이면 ≈45×) · **우리 0.25 µm → 0.46 = 2.2× 과소.**
    ⇒ 생산에서 **PTFE 를 전도 격자에 안 찍는**(`sigma_ptfe` 기본 0) 선택의 사후 정당화이자,
    CL-49 민감도 팔의 절대값을 **규약 의존**으로 읽어야 하는 이유.
  - ✅ **반대로 이 논문이 *메워 준* 칸** (구멍이 아니라 획득):
    `--ptfe-am-bind`(AM 표면 핵생성)는 **이 논문의 핵심 기전 자체**다 — "**NMC 표면 거칠기 ↔ PTFE 표면
    결정자 맞물림(anchor) → 전단으로 unwinding**"(Fig 4A–C; Ariawan 2002·Ardakani 2013 = **압축 + 전단** 조합).
    ⇒ **§F1 순수 가정 → "방향 앵커됨"으로 승격** (크기 0.5 는 여전히 미앵커).
    `vol_conserve`(등체적 인발)·`branch_n = 2`(Fig 4C 화살표 2개)도 정성 지지.
    주석의 **`branch to 10s nm`·`spanning tens of NMC`** 는 **이 논문 문장 그대로 = 앵커 확정**.
  - ⛔ **여전히 못 하는 것**: fibrillation **과정 자체**(우리는 결과를 사후 씨앗한다 — 전단 단계가 없다) ·
    분지 차수/각/간격 · primary : secondary 부피 배분(**논문도 n/a**) · **primary = 다발(bundle)**
    (Fig 4B inset)인데 우리는 **속 찬 원기둥** 가정 ⇒ 같은 겉지름에서 **부피 과대** 가능(충전율 n/a).
  - **백로그**: M-1 주석 정정(앵커/미앵커 분리) · M-2 `PTFE_L` 재검토(논문 하한 >50 µm 보다 짧다, RVE 와 결합) ·
    M-4 **PTFE 표현부피 원장**(SDCP CL-25 방식, vox 0.15/0.125/0.115, rasterize-only CPU — **부호 반전 구간
    d ≈ vox 를 실측**).  ★ **전단 시뮬레이션의 출발점** = `zhang2026_dryprocess_electrode_architecture_cell_level`
    의 CGMD(VGCF–PTFE 전단 커플링) — 우리 리포에 없는 유일한 이웃.

- **★★★ F-P4 · 그 계층에 *숫자* 가 붙었다 — [Lee25-EES] 가 F-P3 의 "구간뿐" 을 정량 표로 바꾼다**
  (2026-09-04 신설, `papers/lee2025_dual_fibrous_ptfe_dry_electrode.md`;
  ⚠ 액체계 LIB — **기하·기전·방법만 전이, 전달 절대값 전이 금지**.  바로 위 **F-P3 [Matthews24] 의 짝**)
  - **획득 = 우리가 갖고 있던 유일한 구멍을 메운다**: F-P3 은 "**분포도·히스토그램·n·평균±sd 전무**" 라고
    적었는데, 이 논문 **Fig S2c 는 정확히 그 표**다 (**stated**, N=100 SEM 이미지 분석):
    | | N | Ø min/max/**avg**/sd (µm) | L min/max/**avg**/sd (µm) | **AR** |
    |---|---|---|---|---|
    | **PTFE fibre** | 87 | 0.017 / 0.096 / **0.048** / 0.03 | 0.175 / 8.783 / **1.294** / 1.43 | **26.96** |
    | **PTFE rope** | 13 | 0.104 / 0.382 / **0.248** / 0.09 | 1.787 / 14.257 / **6.689** / 3.19 | **26.97** |
    + 꼬임수 2–5 (평균 ≈2.54, Fig S2d digitized).
  - ★★★ **`additives.py:38` 감사 종결 (F-P3 M-1/M-2 와 병합)**:
    **`PTFE_D = 0.25` ✅ 앵커됨** (rope Ø 0.248, 0.8 % 차) — 단 **"굵은 rope 집단의 평균"** 이라고 써야 한다
    (개수로는 13 %).  **`PTFE_L = 40` ⛔ 두 출처 어디에도 없다** (이 논문 rope 평균의 **6.0배**, 측정 최장
    14.257 µm 의 **2.8배** / Matthews 하한 >50 µm 보다는 **짧다**).  **`AR ≈ 160` ⚠ 계층 라벨 필수.**
  - ★★★ **새 물리: AR 은 스케일 불변량이 아니다** (두 카드를 겹쳐서만 보이는 것):
    | 계층 | Ø | L | **AR** | 출처 |
    |---|---|---|---|---|
    | primary | 1–3 µm | 100–500 µm | **33–500** (중심 100–200) | [Matthews24] |
    | 중간 | <1 µm | >50 µm | **>50** | [Matthews24] Fig 2A |
    | rope | **0.248 µm** | **6.689 µm** | **26.97** | [Lee25-EES] |
    | fibre | **0.048 µm** | **1.294 µm** | **26.96** | [Lee25-EES] |
    ⇒ **가는 피브릴일수록 덜 세장하다** (단조).  ★ **우리 `(0.25 µm, AR 160)` 은 키메라** — **가는 계층의
    지름 × 굵은 계층의 종횡비**.  그래서 길이가 6배 길어졌고, **우리 침대 두께 30.28 µm 보다 긴 가닥**이 됐다.
    **처방: 계층 A(가는: 0.248/6.689/AR 27, RVE 안에 들어감) 또는 계층 B(굵은: ~2 µm/~300 µm/AR ~150,
    주기경계 관통 필요) 중 하나를 고르고 라벨할 것.  현행은 A 도 B 도 아니다.**
  - ★★ **우리 코드가 이미 가진 노브가 그 표를 맞춘다 (F-P3 의 "100× 를 4× 로 접었다" 에 대한 처방)**:
    `seed_fibre` 의 `branch_*` 위계에서 **자식이 부모와 닮은꼴이면 `branch_vol = branch_len³`** 이 대수적으로
    성립한다 (V ∝ d²L ∝ L³/AR²).  측정값 대입:
    `branch_len` = 1.294/6.689 = **0.1934** · `branch_vol` = **0.007247** ← `0.1934³ = 0.007240`
    (**0.1 % 차로 항등식 ✓**) · Ø 검산 0.248·√(0.007247/0.1934) = **0.0480** ✓ ·
    `branch_n` = 87/13 = **6.69** · 부피 몫 검산 6.69×0.007247/(1+6.69×0.007247) = **4.63 %** ✓
    ⇒ **한 세트가 네 주변분포(Ø비·L비·개수비 87:13·부피비 95:5)를 동시에 맞춘다.**
    ⚠ **한정어 3개**: ⓐ 실물 fibre·rope 는 **부모–자식이 아니라 서로 다른 투입분**(1 wt% 1차 / 2 wt% 2차)
    ⇒ **기하 재현이지 기전 주장이 아니다** ⓑ 부피 몫 95:5 는 ⟨d⟩²⟨L⟩ 편향 + SEM 과표집이 섞인 **우리 계산**이고
    공정 투입비 33:67 과 **3배 어긋난다** ⇒ **`branch_n ∈ [7, 68]` 밴드로 스윕** ⓒ `vol_conserve`(집단 *내*
    분산)와 `branch_*`(집단 *간* 계층)는 **경쟁이 아니라 직교** — 같이 켤 것.
  - 🔶 **사전등록 대상 (미실행)**: `{현행 (0.25,40) · 계층A (0.248,6.689) · 계층A+branch}` × 부피 고정
    (`add_pvs`).  ★ 우리가 유리한 자리: **부피↔형태 교란이 없다** (CL-25/`--step3-sdcp-sphere-d` 와 같은 계약).
    측정 = STEP3 σ_e · pore-τ · PTFE-on-AM coverage.  **`--compare-dir --expect-differ` 강제.**
    🧮 **예상 크기**: 부피 고정에서 객체 수가 **1 : 6.1 : (6.1×7.7)** 로 변하고, **한 가닥이 가로지르는 AM 개수**가
    40 µm → 3–10개 vs 6.7 µm → 1–2개로 바뀐다 ⇒ 차단 위상이 반응해야 한다.
  - ⛔ **여전히 못 하는 것 (이 논문도 못 메움)**:
    - **공정 파라미터**: 혼련이 **수동 막자사발**이라 전단속도·온도·시간 **전부 미기재**, 롤프레스 압력/갭/온도도
      미기재.  ⇒ **fibrillation 을 "무엇으로" 보정할지는 여전히 없다** (유일한 정량 전단 지표 = 별도 kneader
      토크 52.1 → 56.3 N m @10 rpm).  ★ 80 °C 최적 같은 값은 `nam2026` 이 인용한 **다른 논문(ref 77)** 의 것 —
      이 논문 것이 아니다, 혼동 금지.
    - ★ **새로 이름 붙은 구멍: "바인더 투입 스케줄" 축이 우리에게 없다.**  이 논문의 SDE↔DDE 는 **조성 0 변화 ·
      공정만 변화**(3 wt% 한 번 ↔ 1 wt% + 분쇄 + 2 wt%)인데 그것만으로 **σ_e 1.4배 · 인장 3배 · 산포 CV
      22 % → 1.6 %** 가 난다.  우리 `PTFE_FIBRIL`(handmix 0.45 / high-shear 1.0)은 **전단 세기** 축이라
      **이 축을 대체하지 못한다**.  §F1 규율대로 **훅만 만들고 값은 만들지 말 것.**
    - **피브릴 치수가 압력·온도의 함수가 아니다** — 한 조건(DDE 2차 kneading 후)의 한 세트뿐.
    - **NCM 입도(PSD) 미기재** ⇒ packing/Furnas 축 불가.  **다압력 0** ⇒ Heckel 불가.
  - ⚠ **"두 집단" 은 데이터가 분리한 것이 아니다** (우리 픽셀 측정, Fig S2a bin 폭 ≈0.0082 µm):
    fibre 끝 0.096 ↔ rope 시작 0.104 사이는 **빈 bin 딱 1개**.  정말 넓게 빈 구간(0.18–0.22 · 0.32–0.37)은
    오히려 **rope 계급 안쪽** = 13개짜리 희박 표집.  ⇒ **"bimodal 피브릴 PSD" 로 인용 금지**,
    **"Ø ≈ 0.10 µm 에서 자른 소프트 분류"** 로 쓸 것.  (공정상 두 투입분이 실재하는 것은 별개로 사실이다.)
  - ⚠ **micro-CT 로도 못 본다**: 그들 복셀 **650 nm** 는 rope Ø **248 nm** 의 **2.6배** ⇒ Fig 3 의
    "pore–CB–PTFE 상" 은 **세 상의 혼합 저밀도상**이지 피브릴 망이 아니다.  ★ **F-P3 구멍 ② 의 실험판**:
    문헌의 이미징도 우리 격자와 **같은 이유로** 피브릴을 놓친다 — 표현 문제이지 우리만의 결함이 아니다.

- **★★★ F-P2 · 첨가제 *형태* 축(film ↔ cluster)이 우리에게 없다 — [Duquesnoy20] 알고리즘 이식**
  (2026-09-03 신설, `papers/duquesnoy2020_calendering_ml_mesostructure_generator.md` §4.2, **MIT 라이선스**).
  - **구멍**: 우리 `seed_sdcp` / `seed_sheath` / `additive_dispersion` 은 첨가제의 **위치 분산**은 다루지만
    **형태 축이 없다**. 같은 부피의 SDCP/VGCF 가 **막**으로 퍼지느냐 **덩어리**로 뭉치느냐는 σ_e 연결성을
    바꾸는데 우리는 그 노브를 갖고 있지 않다.
  - **그들 해법 (스칼라 2개, `AddSurf3.m`)**: 후보 pore 복셀은 **26-이웃 안에 고체가 있어야** 유효
    (⇒ 공극 한복판 핵생성 불가). **AM 에만** 닿는 자리는 확률 `probaId` 로 기각(↑ → **cluster**),
    **CBD 에만** 닿는 자리는 확률 `probaAM` 로 기각(↑ → **film**), **둘 다 닿으면 무조건 수용**
    (⇒ 삼중선이 항상 전진 = 막이 퍼지는 동력). 논문은 `0.5/0.5` 한 점만 썼다 = **축을 만들어만 놓고
    쓰지 않았다.** ⚠ `probaId = 1` 은 **데드락**(CBD 시드가 없어 무한루프).
  - **이식 계약** (우리가 그들보다 유리한 자리): 부피를 고정한 채 형태만 바꿔야 뜻이 있는데,
    우리는 이미 `--step3-sdcp-sphere-d` 로 **SDCP 표현부피를 참값의 0.986** 에 고정해 뒀다(CL-25) ⇒
    **부피↔형태 교란이 없다**. 그들은 그 보장이 없어 film 끝이 §B 대로 원리적으로 막혀 있다.
    스캔 = `{cluster, mixed, film} × {SDCP, VGCF}` → STEP3 σ_e, **`--compare-dir --expect-differ` 로 강제.**
  - 🔶 사전등록 대상 (미실행).

- **★★ F-P3 · ML 타깃 *축퇴* 자동 게이트가 없다 — [Duquesnoy20] 이 그 실패의 교과서 사례**
  (2026-09-03 신설, 같은 카드 §7.3).
  - **관측(내 산출, 그들 공개 880행 전수)**: 보고된 `active_surface` 는 **100·ε_cal/(1−ε_cal) 와 R² = 0.9964**
    (잔차 평균 −0.73 %p, sd 0.40 %p). 즉 **pore 상에 "속(bulk) 복셀"이 없다** = §B 의 `d_h/dx ≈ 1` 과 같은 사실.
    `log τ_liq` · `log τ_sol` 도 `log ε_cal` 2차식으로 **97.6 / 96.4 %** 설명된다.
    그들 자신의 상관표(SI Table S3)가 `ρ(AS, ε_cal) = +0.997` · `ρ(τ_sol, ε_cal) = +0.979` ·
    `ρ(σ_eff, ε_cal) = +0.985` 로 이미 말하고 있다.
  - **결과**: SISSO 의 `R² = 0.978–0.995` 는 대부분 **해석적 ε_cal 다항식의 재학습**이고,
    **ε_cal 로 설명되지 않는 유일한 출력**(`%CC-AM`, ε 대비 R² = 0.19)이 **정확히 SISSO 가 실패한 출력**(0.766).
  - ★ **우리는 같은 함정을 이미 밟고 닫았다** — `use_porosity_pct` **REJECT**(학습·노출 금지):
    `ε = C − φ_SE − φ_AM` 는 **정확한 항등식**이고 raw DEM 닫힘이 `1.0000±0.0000` 이라 "φ 너머 정보 0",
    porosity 는 회귀가 아니라 **계산**해야 한다. ⇒ **frame[4] 외부 검증**이 성립한다: 같은 교훈에
    독립 도달했고, 그들은 못 잡아 R² 0.995 를 물리로 보고했다.
  - **실행**: 그 수동 판정을 `ml_design_structure.py` 의 **상주 사전검사**로 승격 — 학습 전에 각 타깃이
    다른 타깃/입력의 대수적 함수인지 검사하고 `R² > 0.99` 면 회귀 금지·항등식 사용. (미실행)
  - ⚠ **반대로 그들이 우리보다 앞서는 두 축도 기록해 둔다**: ① **SISSO 는 해석식을 뱉는다**(Eq. S4–S8) —
    우리 구조 predictor 는 식을 안 뱉는다 ② **SISSO 는 입력의 차원을 명시적으로 취급**한다 —
    우리 회귀는 무차원화를 안 한다. (그 밖의 축 — 중첩 CV · n/k ≥ 15:1 · leverage 게이트 · PI 커버리지 ·
    유도량 곱항 제한 — 은 전부 **우리가 엄격**하다. 그들은 80/20 단일분할이고, 그 "440점 validation
    세트"조차 같은 설계격자를 **~4 µm 밀어 끼운 보간**이라 out-of-distribution 이 아니다.)

- **★★★ F-P1 · 앵커의 *측정 조건*이 우리 문서 어디에도 없다 — D13 펠릿 보정** (2026-09-03 신설,
  `papers/jung2026_pamps_cnt_crosstalk_high_loading_lmb.md` §0, 계기 = 원고 `[36]` provenance 확인).
  - **사실**: D13(`docs/reviews/pellet_calib_freeze_20260825.md`)이 동결한 ① σ_ion(SE)\*=3.57e-3 ·
    ④ σ_e(SE)\*=3.0e-8 은 **원고 저자 자체 측정**(Fig 2h·2i, S8·S9)이고 인용된 `[36]`(Jung 2026)은
    **선례 인용**이다 — 그 논문에는 LPSCl·펠릿·9:1·DC 분극이 **하나도 없다**.
  - **구멍**: 그 측정의 **성형압 · 측정 시 인가압 · 온도 · 펠릿 두께/면적 · 블로킹 전극 재질**이
    **원고 Experimental Section 에도 없다** (433/200 MPa 는 mold cell 조립압으로 별개; 30 °C 는 사이클 조건).
  - ⚠ **이것은 VGCF 83 S/cm 사고와 같은 유형**(조건 없는 값이 앵커가 됨)이고, 차이는 **출처가 우리
    안에 있어 물어보면 닫힌다**는 것뿐이다.  ⇒ 닫기 전까지 D13 앵커는 **`조건 미기록`** 라벨 필수.
  - **실행(런 불필요, 이메일 1통)**: 협력자에게 위 5개를 질의 → 답을 D13 문서 §1 표에 기입.
  - 🔶 파생 후보(사전등록 대상): PTFE 를 **완전 차단(sid 9)** 으로 찍는 현행 표현이
    D13 의 **−26.1 % 잔차**와 **부호가 맞는다**(표현이 실물보다 강하게 막음; Kang(J) 실측
    PTFE 필름 σ_ion = 4.88×10⁻⁶ S/cm = 절연 아님).  **유한 σ_PTFE 훅**을 한 축만 바꿔 시험할 것
    — ⚠ 격자 양자화 축(block\* 0.12↔0.17)과 **교락**되므로 동시에 바꾸지 말 것.

- **★★ F-P2 · σ_e 절대값을 "규약 없이" 비교하고 있었다 — 면내 4pp 축이 우리에게 없다**
  (2026-09-03 신설, 같은 카드 §7.4).  같은 "전극 전자전도도" 가 **5 자릿수** 벌어진다:
  **면내 4-point probe ≈8.5 S/cm**(Jung Fig S5, 액체 LIB 전극) · **우리 복셀 FV 0.0727** ·
  **관통면 대칭셀 TLM 1.21×10⁻⁴**(우리 원고 Fig 4c).
  - ⇒ **CL-38 의 "440배" 는 "관통면 TLM 대비" 규약을 붙여야 뜻이 있다** (반증은 아니다 —
    Jung 은 LPSCl 0 % · CNT · 면내로 세 축이 동시에 다르다).
  - **우리에게 없는 것**: 같은 전극의 **면내 4-point probe 실측**.  원고에는 SSRM 국소 저항맵은
    있으나 4pp 는 없다 ⇒ 두 규약 사이의 **우리 전극 고유 비**를 모른다.
  - **흡수 경로**: 협력자에 4pp 1점 요청(장비 문턱 낮음) → 면내/관통면 비를 우리 침대에서 확정하면
    CL-38 의 "그 차이의 이름은 접촉저항" 이 **정량 분해**된다.
  - ★ **이온 축에도 같은 종류의 잔차가 있다** (CL-38 부수, 2026-09-02): SI v6 Table S4 `Rion`
    59.61 → 56.45 Ω·cm² ⇒ **실험 σ_ion 비 1.056** vs **우리 8팔 ≈0.99** = **방향이 다르다**.
    Fig 2h(PTFE ×0.27 · SDCP ×0.80)를 보면 PTFE 1→0.5 wt% 치환은 이온을 **올려야** 하므로
    **우리 PTFE 이온 차단 표현이 실물과 어긋난다**는 후보가 **D13 −26.1 % 잔차와 같은 방향**으로 선다.

- **★★★ F-σAM · 우리 σ_e 에는 SOC(리튬 함량) 축이 없다** (2026-08-25 신설,
  `papers/aminchiang2016_nmc_electronic_ionic_transport_vs_li.md`).
  - **실측**: NMC 의 σ_e 는 x = 0 → 0.75 에서 **4–5 자릿수** 변한다 (30 °C: NMC333 5.0 × 10⁻⁵ → 7.9 ·
    NMC532 1.9 × 10⁻³ → 13.8 mS cm⁻¹).  **초기 10 % 탈리튬화만으로 152–418×.**
  - **우리**: `SIGMA_AM_ELECTRONIC` · `σ_S` · `σ_P` 전부 **x 무관 스칼라**다.  STEP4 는 x(t) 를 이미
    알고 있는데 σ_e 로 **전달되지 않는다.**
  - ⇒ **방전 심부에서 전자망을 크게 과대평가한다** = 저-SOC 율특성 저하의 잠재 기전을 우리가 못 본다.
  - **흡수 경로 (미실행)**: `σ_AM(x) = σ_AM,ref · 10^{f(x)}` 로 **형상만** 빌리고 진폭은 우리
    앵커에 고정 (§F1 ASSUMED-FORM 라벨 필수 — **333/532 곡선을 811 에 그대로 씌우면 안 된다**).
    충돌 점검 대상: `--sigma-am-e`(voxel) · `--cam nca` 프리셋 · coating 프리셋.
  - ⚠ **선행 조건**: 위 §B 의 **σ_AM 감도 프로브**가 먼저다.  비(ratio)가 σ_AM 에 둔감하다는 것이
    확인돼야 "SOC 축 추가가 상대비교 결론을 흔들지 않는다"고 쓸 수 있다.

- **★★ F-V1 · 우리 E-보정은 *거시 평균*에 맞췄고, 파단이 사는 *힘의 꼬리*는 고정하지 못한다**
  (2026-08-25 신설, `papers/vanlew2015_modifying_youngs_modulus_distribution.md` §6.2·§11-②).
  Van Lew 의 7침대 실측이 이 분업을 깨끗하게 보여준다:
  · **거시 응력–변형은 E 가 지배** — *"the **largest contributor** to stress–strain response is the Young's
    modulus.  The coefficient of friction and radius distribution had comparatively **insignificant** influence."*
  · **그러나 접촉력 분포의 *본체*는 7침대 전부 겹치고**(*"the majority of the contacts in all the beds are
    **equally small**"*), **갈리는 것은 꼬리뿐**이며 **그 꼬리는 μ 가 지배한다**
    (*"higher coefficients of friction generally have **higher peak contact forces**"*).
  ⇒ **우리는 E_eff 를 porosity(거시 평균)에 맞췄다 ⇒ 그 보정은 꼬리를 고정하지 않는다.**
     그런데 우리 **Auerbach 취성 · fracture-aware Holm(f_intact)** 은 전부 **꼬리 사건**이다.
  → **실행**: `f_broken@300 = f(μ_pp, μ_pw, COR)` at E_eff 고정 OAT 1장.
     ★ **F-C1 의 `ε@300` OAT 와 같은 런에서 동시에 뽑힌다** — 비용 공유, 별도 런 불필요.

- **★★ F-V2 · 연화가 파단 *문턱*까지 내리는가 — 감사되지 않은 부작용 후보 (사전등록 대상).**
  Van Lew Eq.(7): 랩 압쇄 변형에너지를 침대 접촉에 이전하면 **임계력 `F_c = C·(E*)^{2/5}(R*)^{1/5}(W_ε,l)^{3/5}`**,
  즉 **F_c ∝ E^{2/5}** 다.  ⇒ **E 를 낮추면 접촉력만 내려가는 게 아니라 압쇄 문턱도 같이 내려간다**
  (그들 1.84× 연화 → 문턱 **−21 %**).  ★ **논문은 이 역효과를 인지하지 못했고, 그 결과 자기 Table 1 에서
  한 쌍이 뒤집혔다**(A.1 0.3 < B.1 0.6, 하필 최저마찰·단분산 기준 케이스 — 카드 §5.3 이 이것을
  "꼬리 삭감 vs 문턱 하락의 경합"으로 설명한다).
  → **우리 질문 (미확인)**: 우리 **Auerbach 임계하중이 E_SE 에 의존하는가?**  일반적으로 cone-crack
    임계하중은 E 를 통과한다.  의존한다면 **18× 연화가 파단 예측에 감사되지 않은 부작용**을 남기고 있다.
  → **판정 설계**: E_SE ∈ {1.35, 2.0, 24} pure-SE 침대에서 **접촉력 분포**와 **f_broken** 을 **따로** 찍어
    *"힘이 줄어서"* 인지 *"문턱이 내려가서"* 인지 **분리**한다.  ⚠ 방향 예상이 갈리므로 **런 전 사전등록**할 것.

- **★ F-V3 · 강도(strength)에 분포를 주지 않고 있다.**  Van Lew 는 **E 뿐 아니라 압쇄강도(W_ε,l)도
  입자마다 실측 분포에서 무작위 배정**한다.  세라믹 파단의 정본 통계는 Weibull 이므로 방향은 물리적으로 옳다.
  우리 AM/SE 파쇄 판정은 (확인 필요) 결정론적 문턱으로 보인다.
  ⚠ **선행조건 = NMC811 / LPSCl 단일입자 압쇄강도 *분포* 실측.**  없으면 §F1 훅만 — 값 날조 금지.
  ⚠ 또한 Van Lew 자신은 **W_ε,l 분포의 모수를 하나도 보고하지 않는다** ⇒ 그의 수치를 빌려올 수도 없다.

- **★★★ 보정 규범 미충족 4건 — Coetzee 2017 기준 (2026-08-25 신설, `papers/coetzee2017_dem_calibration_review.md`).**
  리뷰가 요구하는 것 중 **우리가 아직 못 한 것**만 모았다.  §A 의 Coetzee 항목(우리에게 유리한 쪽)과 짝이다.
  - **F-C1 · 유일성을 한 번도 시험하지 않았다.**  리뷰 처방(§5 p.123): *"more than one experiment should be
    conducted and **each experiment should isolate a single parameter** …, or the combined results from more
    than one experiment should provide a unique set."*  우리는 **1 관측량(porosity@300) → 1 파라미터(E_eff)**
    이고, μ·COR·ν 는 문헌값 고정이다.  형식상 유일하지만, "구속 단축압축이 마찰에 둔감하다"는 근거가
    **Coetzee & Els [25]/[205] 의 파쇄암·옥수수·저응력 결과**를 빌려온 것이고 **우리 계에서 재현된 적이 없다**.
    → **실행**: E_eff 고정, μ_pp·μ_pw·COR ∈ {0.2, 0.4, 0.6} OAT 로 ε@300 을 재는 **민감도표 1장**
    (기존 pure-SE 침대 재압축 6–9 런).  ∂ε/∂μ ≈ 0 이 나와야 "우리 보정은 파라미터를 고립시킨다"고 **쓸 자격**이 생긴다.
    ★ 설계는 베낄 것이 있다 — `bazzoun2025_dem_parameter_sensitivity_assb_cathode` 가 **우리 소재계·같은 LIGGGHTS**
    에서 8입력 OAT 를 이미 했다(μ_CAM-SE 최강 민감).
  - **F-C2 · 검증이 보정과 "충분히 다르지" 않다.**  리뷰(§2 p.106): *"the calibration experiment **is different
    from** the final experiment"*; (§5.2 p.125, Derakhshani 비판): *"It would be better to perform a validation
    experiment **totally different** … because if it is very similar, the mechanisms involved would be similar
    and **one would expect good results**."*  우리 3대 검증을 이 자로 재면 —
    · **Heckel 4압력** = 같은 시험의 다른 하중 (같은 기전) · **Cronau overlap 11–12 %** = 같은 런의 다른 관측량 ·
    · **독립 MPM 이 같은 18× 요구** = §8 (p.136) 이 허용하는 *"results from other numerical analyses"* ✅ 유효,
      단 인용 시 **frame[4] 조건(서로에게 맞추지 않았음)** 을 반드시 병기해야 순환이 아니다.
    → **가장 규범-정합적인 한 수** = 압밀 보정을 **전달 실험**(Bazzoun σ_eff,ion EIS · Minnmann EIS-TLM · Oh bimodal)
    으로 검증 (기전이 완전히 다름).
  - **F-C2′ · 그런데 리뷰의 두 번째 요구가 그 길을 막을 수 있다.**  리뷰는 *검증시험이 그 파라미터에 **민감**해야*
    한다고 요구한다(§5.2 p.125).  그런데 우리 사내 실측은 **σ 가 E_eff 에 둔감**하다고 말한다 —
    *"σ_ionic 은 E 가 아니라 porosity 를 따른다"*, *"E 1.35 ≡ 1.5 는 구조·역학·전달 전 축에서 동일 regime"*.
    ⇒ **σ-검증을 쓰기 전에 σ 의 E-민감도를 먼저 재야 한다.**  둔감으로 판명되면 후보를 바꾼다:
    (a) 조성 스윕 **Furnas dip 위치**(기하 지배 → E 의존성이 porosity 와 다름) (b) **다압력 두께·스프링백**.
    ★ 부작용은 오히려 기회다 — σ 가 porosity 에만 민감하다면 **실질 보정변수는 porosity** 이고,
    *"E_eff is the **micro parameter** adjusted so that the assembly reproduces the measured **macro** porosity;
    it is a **model parameter**, not the SE Young's modulus"* 가 리뷰 §1(p.105)과 정확히 같은 어법이 된다.
  - **F-C3 · 강성↔배위수 결합이 전달 그래프를 오염시킬 수 있다 (미측정).**  **Ng & Asce [193]** (p.130):
    *"**Decreasing the particle stiffness resulted in a higher coordination number** and these two effects
    balanced each other"* — 역학은 상쇄돼도 **접촉망은 바뀐다**.  우리는 E_eff 를 **역학(porosity)** 으로 정한 뒤
    **그 침대의 접촉망**으로 σ 삼중항을 푼다 ⇒ **역학 보정이 전달 그래프를 정의한다**.  사내 확인은
    **1.35 ↔ 1.5 구간뿐**(overlap 1.75 vs 1.74 %, ⟨δ⟩ 0.0739 vs 0.0743 µm = 동일 regime)이고
    **24 → 1.35 구간은 미측정**.
    → **실행**: 같은 침대를 E = {24, 5, 1.35} 로 압축해 **Z(배위수)·접촉면적 분포·σ 삼중항**을 나란히.
    Stage-E(Tabor+volume) 면적 재유도가 이 오염을 얼마나 흡수하는지가 그 표에서 보인다.
  - **F-C4 · 다압력 사용은 리뷰 기준 외삽이다.**  Li [189] (p.129) / Franco [196] (p.130) 의 "보정 응력 = 응용
    응력" 규칙은 300 MPa 에서는 지켜지지만 **100/200/600 으로 확장하는 순간 우리를 문다**.  방어 가능한 유일한
    서술: *"E_eff 는 300 MPa 에서만 맞추었고 나머지 압력은 **예측**"* + Heckel R²=0.965 를 **적합도가 아니라
    예측 정확도**로 제시.  ⚠ **원고·CLAUDE.md 현행 표기("DEM pure-SE 4압력")는 적합만 적혀 있어 오해 소지** — 문구 점검 필요.
  - **F-C5 · 구(sphere) + rolling friction 없음의 원리적 한계 (해소 불가, 고지 대상).**  **Coetzee [62]** (p.113):
    *"Spherical particles without rolling friction … **could not be calibrated** … **even when high particle
    friction coefficients were used**."*  + **Santos [170]** (p.125): 구형 입자는 보정값이 *"**cannot be
    generalised**"*.  우리 타깃은 마찰이 아니라 porosity 라 직격은 아니나, **우리 침대의 전단강도는 원리적으로
    과소**이고 그 결손도 E_eff 에 흘러든다.  ⇒ `E_eff = 1.35 GPa` 은 **{구 근사 + hooke/hysteresis + 재배열·
    GB slide·미세파괴 결손}의 합산 상수**로만 보고할 것 (우리 frame[2] 서술 그대로 — 리뷰가 그것을 **지지**한다).
  - **F-C6 · 보고 서식 (저비용, 즉시 흡수).**  리뷰 §1 (p.105) 은 *"**whether they were measured or calibrated
    is not clear**"* 를 문헌의 결함으로 지목하고, 리뷰 자신은 **Table 1(bulk-calibrated) / Table 2(directly
    measured)** 로 **provenance 별로 표를 가른다**.  → 우리 SI 파라미터 표에 **`source`(measured/calibrated/
    literature/assumed) + `code` + `contact law` + `value type`(particle vs contact)** 열 추가.
    ⚠ **"리뷰가 이 서식을 규정한다"고 쓰면 과장** — 명시 처방은 없다(=n/a).  근거는 §1 의 결함 지적 + 리뷰의 자기 실천.
    ★ 특히 §4 (p.122): 코드에 따라 **입자강성 지정 vs 접촉강성 지정**이 다르고 후자는 **직렬 두 스프링 = 절반**
    이므로, `E_eff` 가 **재료(입자) 입력값**임을 표에 못 박아야 한다.
  - **F-C7 · 그림 양식 2종 (즉시 흡수).**  **Fig 32/33** = *보정 곡선 + 실험 min/avg/max 수평 밴드*
    (우리 `ε vs E_eff` 곡선 + Minnmann 밴드로 바로 재현 가능) · **Fig 25** = *두 관측량의 등고선 교차 = 유일해*
    (F-C1 과 F-C2 를 **한 장에** 해결하는 목표 그림).

- **★★ 우리 DEM 에는 *접촉 간 결합(nonlocal / multi-contact)* 축이 통째로 없다**
  (`papers/gonzalez2012_nonlocal_contact_confined_granular.md`, JMPS 2012 — 상세는 §A/§B).
  우리 접촉력은 **엄밀히 pairwise-additive** 다: 접촉 ab 의 힘은 δ_ab 와 이력변수만의 함수이고,
  같은 입자의 다른 접촉이 무엇을 하든 **영향을 주지 않는다**.  Gonzalez & Cuitiño 는 그 가정이
  **구속된(confined) 침대에서 깨진다**는 것을 **Tatara 고무구 실험 + FEM + 구의 정해**로 보였다.
  - **없어서 생기는 구체적 결손 4개**: ① 같은 겹침에서 **접촉이 실제보다 무르다** (⇒ 우리 18× 연화는 **하한**)
    ② 같은 겹침에서 **접촉반경이 실제보다 작다** (⇒ Holm σ 가 **과소**, `(1+Δ)^{1/3}` 만큼)
    ③ **2·3차 접촉 개시 밀도**를 예측하지 못한다 (⇒ Heckel 무릎의 물리 귀속이 열려 있다)
    ④ **겹침 0 접촉**을 표현하지 못한다 (⇒ 접촉망 위상이 규약에 갇혀 있다).
  - **왜 아직 안 하나 (정직)**: (i) **소성판이 없다** — 이 논문은 **탄성 전용**이고, 우리 300 MPa 는 소성 지배다.
    소성 비국소는 **Harthong 2009**(IJSS 46, 3357)가 유일한 후보인데 **litdb 미보유 + fitting 필요**.
    (ii) LIGGGHTS 이식이 **pair_style 교체 수준이 아니다** (스텝 내 수렴 반복 · halo 확장 · 이력변수 충돌).
  - **다음 한 걸음 (저비용·즉시)**: **P0 후처리 진단** — 기존 덤프에서 `g_NL` 을 1회 계산해
    Δ 히스토그램 · 놓친 접촉 수 · σ 보정 상한을 낸다. **DEM 재실행 0 · 코드 변경 0.**
    ⚠ 판정선은 **런 전에 사전등록**하고 결과는 **측정 서술**로만 (보정 적용은 별건, 이중계상 경고 §B).
  - **확보 1순위 문헌**: **Harthong, Jérier, Dorémus, Imbault, Donzé (2009)**,
    *"Modeling of high-density compaction of granular materials by the Discrete Element Method"*,
    **Int. J. Solids Struct. 46, 3357–3364** — **비국소 + 탄소성 + 고밀도**, 즉 이 논문의 소성판.
    ⛔ litdb 미보유.  ⚠ 그쪽은 **FEM 에서 fitting** 하므로 자유변수가 있고 격자별 case-by-case 특성화가 필요하다
    (Gonzalez §1 이 그 한계를 명시).
  ★ **2026-11-12 보강 — [Harthong09]** (`papers/harthong2009_high_density_compaction_dem_voronoi_contact_law.md` · DOI 10.1016/j.ijsolstr.2009.05.008) — 위 '⛔ litdb 미보유' 는 이 카드로 낡았다.  원문 대조: ① **'탄소성' 은 일부** — DEM 법칙 (식 10) 은 탄성 없는 강소성 멱법칙 (식 2) 에 맞춤 · 제하 가지 없음 ② **자유변수** = 계수 함수 5 (α₁ = 0.97 − 0.58n₂ · β₁ = 1.75(1 + n₂/2) · γ₁ = 15/(1 + 3n₂) − 4 · δ₁ = 8 · α₂ = 15(1 − n₂/2)) = 인쇄 숫자 10 · 맞춘 대상 = 단순 입방 격자 FE (단순 압축 · 정수압) ③ **'격자별 case-by-case 특성화 필요' 는 Gonzalez 쪽 비판이다** — 원문은 반대로 SC → 무작위 · 모든 하중 외삽을 주장 (p.3358) · 실제 검증은 BCC · 무작위 정수압뿐이고 어긋남 (2 차 접촉 지연 · BCC die 옆 힘 +19–23 % · 무작위 중간 밀도 ρ 0.6–0.75 에서 식 (10) = FE 의 0.67–0.77 배 [판독]) 이 남는다 ④ 결합 = 입자 Voronoï 국소 상대밀도 (변위 · 응력 기반 아님) — 위 P0 (`g_NL` 후처리 진단) 의 소성 짝을 원하면 같은 덤프에서 입자 셀 상대밀도 분포를 내는 진단이 먼저다 [카드 추론].

---

- **★★★ 탄성 파라미터 축의 미충족 5건 — Paulick 2015 기준 (2026-08-25 신설,
  `papers/paulick2015_elastic_particle_properties_dem_review.md`).**
  §A 의 Paulick 항목(우리에게 유리한 쪽)과 짝이다.  ⚠ 이 리뷰의 **(a)/(b) 라벨은 Coetzee 카드와 번호가 반대**다 —
  여기서는 **(a) = 속도용 감소 · (b) = 벌크-맞춤 보정**.
  - **F-P1 · ⚠⚠ F-C2′ 의 근거 문장이 잘못됐다 (즉시 정정 대상).**
    현행 F-C2′ 는 사내 관측 *"E 1.35 ≡ 1.5 는 전 축에서 동일 regime"* 을 **"σ 는 E_eff 에 둔감"의 증거**로 쓴다.
    **그것은 E 를 11 % 바꾼 실험**이고, Paulick 이 4건으로 확립한 **선형 벌크계수 법칙이 예측하는 응답도 11 %**,
    우리 실측 ε 13.47 vs 12.77 ± 0.31 %(3 seed)는 **시드 산포 안**이다.
    ⇒ **둔감의 증거가 아니라 "11 % 는 우리 잡음 이하"의 증거**이며 선형법칙과 **완전히 양립**한다
    (리뷰의 스윕 폭은 10× ~ 10⁷×).  **리뷰어가 먼저 잡는다.**
    → **대체 문장**: *"E-민감도는 우리 코퍼스에서 **아직 측정되지 않았다**."*
    → **해소 런(사전등록 대상)**: `E_eff ∈ {0.45, 1.35, 4.0} GPa`(×3 간격, ~1 decade) × 동일 시드 × 300 MPa servo,
      관측 = ε_sphere · ⟨δ⟩/d · **max δ/d** · Z · σ_ionic.  1차 판정 = **선형 벌크계수 법칙이 우리 계에서 성립하나**,
      2차 = `dlnσ/dlnE`.
  - **F-P2 · ★★ E-민감 *검증시험* 이 하나도 없다 — 그리고 리뷰가 후보를 지목해 준다.**
    F-C2(보정과 *다른* 시험) × F-C2′(그 파라미터에 *민감한* 시험) 를 **동시에** 만족하는 후보는,
    우리가 아는 한 **구속 벌크계수(제하–재하)** 하나다.  Paulick 이 **4 그룹 독립 · 10×~10⁷× 폭 · 선형**으로
    확립한 **가장 이득이 큰** E-관측량이고, Coetzee & Els [21] 의 규약은
    ***"once a stable hysteresis loop was reached"*** = **제하–재하 강성** — 즉 우리 `hooke/hysteresis` 의
    **k₂(제하강성)** 가 지배하는 양이다.
    → **실행**: pure-SE 침대를 300 MPa 로 누른 뒤 **제하–재하 사이클** → M = dσ/dε 를 DEM 에서 산출.
    ⚠ **실험 앵커 부재** — LPSCl 분말 오이도미터 제하–재하 계수가 **리포에 없다** (n/a, 문헌 탐색 필요).
  - **F-P3 · ⚠ 힘사슬·수직력 *분포* 를 한 번도 검증하지 않았다 (리뷰가 명시한 연화의 대가).**
    §2.2 p.71: *"a scale down in stiffness … **different force chains and distributions of normal force values
    may develop**"*; Xu [38] 정량 = **÷1000 연화에서 평균힘 1.5×, 최대힘 8.98×**.
    우리 σ 삼중항은 접촉당 힘→면적→Holm 저항의 망이라 **분포에 민감**한데, 우리가 대조한 것은 **porosity(1차 모멘트급)**
    뿐이다.  Stage-E capped area 가 부분 대응이지만 **분포 자체는 미검증**.
    → **최소 대응(저비용)**: 덤프에서 **`max δ/d` 와 p99 분위수**를 리포트 항목에 추가.
      리뷰는 *"maximum overlap … or the average overlap"* 을 **둘 다** 쓰라 하고, Table 3 은
      **평균 0.6 % 일 때 최대 15 %** (**25× 차**) 임을 보인다 — 우리는 ⟨δ⟩ 만 낸다.
  - **F-P4 · ⚠ 재인용 오류 정정 (2× 과장) — 위 W3 및 Coetzee 카드에 적용.**
    W3 와 `coetzee2017_dem_calibration_review.md` 는 Paulick 권고를 **"≤1 % of particle *radius*"** 로 적고
    **"우리는 22–24× 밖"** 이라 쓴다.  **1차 자료는 두 곳 모두 "1 % of the particle *diameter*"**
    (§4 p.75 · §5 p.75).  ⇒ **정확한 배수는 11–12× 이지 22–24× 가 아니다.**
    (radius 로 말한 것은 Paulick 의 권고가 아니라 **Cleary & Hoyer 의 "평균 0.6 % of radius"**다.)
    ★ **그래도 가드레일 밖이라는 사실은 변하지 않는다** — 정정의 목적은 방어가 아니라 재인용 정확성.
    ★★ **그리고 W3 의 판정 자체가 더 강해진다**: 봉투계산(단분산·Hertz·Z=6·φ=0.64·ν=0.30·300 MPa)으로
    **실물 E=24 GPa 로도 δ/d ≈ 7.6 %** 이고, **1 % 를 지키려면 E ≈ 500 GPa**(강철의 2.5×)가 필요하다.
    ⇒ **이 가드레일은 우리 보정이 어긴 것이 아니라 "탄성-구 DEM 으로 300 MPa 를 누르는 것" 자체가
    원리적으로 못 지키는 것**이다.  탈출구는 둘뿐 — **경로 A(항복캡, `contact_models_layer_map.md` §2)** 와
    **MPM(진짜 형상소성)**, 둘 다 이미 우리 자산이다.  ⚠ 봉투계산은 **order-of-magnitude 전용**.
  - **F-P5 · ⚠ 미감사: `hooke/hysteresis` 의 k̂₂ ↔ COR 정합.**  §4 p.75:
    *"the coefficient of restitution in normal direction corresponds to **the square root of loading to
    unloading stiffness**"* (선형 모델).  우리 덱이 **COR 과 k̂₂ 를 독립 설정**한다면 둘이 모순일 수 있다.
    → 입력덱 1회 확인 (현재 **n/a**).  ★ 만약 E 스케일이 **k₁ 만 바꾸고 k₂/k₁ 비를 보존**한다면
    **COR 은 불변** → *"우리 연화는 COR 을 오염시키지 않는다"* 는 방어 문장 1줄을 얻는다.
  - ★ **field-level 상태 서술 (면죄부 아님)**: 리뷰가 §4 p.75 에서 **미해결로 지목한 두 영역이 하필 우리 자리**다 —
    *"**only little research on the influence of contact stiffness on bulk behaviour of powders** has been
    conducted.  Due to high computational efforts in case of numerically describing **fine powders**, also the
    influence of contact stiffness during **particle upscaling** should be investigated."*

- **★★ Duquesnoy 2023 (Franco/ARTISTIC, LIB NMC111 습식) = 우리 5-Phase 로드맵의 *published archetype* — 최적화 loop 전체가
  흡수 대상** (digest `papers/duquesnoy2023_ml_multiobjective_manufacturing_optimization.md`, CSV
  `docs/data/duquesnoy2023_manufacturing_optimization.csv`).  **they-lead / we-lead / adopt** 로 정리:
  - **THEY LEAD (그들이 앞섬 — 우리 Phase 3–5 미완):**
    - ★ **닫힌 역설계 loop 완성·published·실험검증:** 물리시뮬(CGMD 슬러리→CBD-shrink 건조→DEM 캘린더링, LAMMPS 174건)
      → **Sobol(+Saltelli) DOE** space-filling → **SISSO** symbolic regression(물성=Σc_i·d_i, 3-descriptor, l₀; R² 0.91–0.985)
      → **베이지안 다목적최적화**(GP + **GP-Hedge**(LCB+EI+PI) + 스칼라화 **C_f=¼[Σy²_min+Σ(1−y)²_max]** 등가중, 300-iter)
      → 역설계 최적 **AM/SC/CD=90.4/58.1/28.4 %** → **실물 전극 제작·EIS 검증**(τ 1.8·density 2.6·porosity 29 %).
      우리는 Phase 1(σ 삼중항 스케일링)만 완료, Phase 3–5(predictor→2D synth→layering)는 계획만 → **그들 loop 기계장치가
      우리 로드맵의 de-risking + 직접 청사진.**
    - **SISSO auto symbolic-regression:** 우리 σ 폼은 *손유도 physics-prior + OLS/Ridge*.  SISSO 는 feature-space(연산자
      {+,−,×,²,³,⁻¹,√,³√,log,exp} 재귀 rung) + l₀ screening 으로 *자동* 발견.  우리에겐 없는 도구.
    - **Sobol space-filling DOE:** 우리 corpus 는 ad-hoc + `active_learning_suggest.py`(exploit corner 수렴) → **exploration 약함**.
    - **자체 실험 fabrication:** ML 최적전극을 실제로 만들어 검증(우리는 문헌 앵커 차용).
  - **WE LEAD (우리가 앞섬 — 그들 비운 칸 = 우리 novelty 위치):**
    - ★ **구조→σ 기계론 (그들 black-box):** SISSO 는 제조→물성 *직결*, 구조 우회 → "왜" 못 답함.  우리는 DEM+MPM 구조 →
      Kirchhoff/Holm σ → 스케일링 → 구조 descriptor(φ·CN·cov·τ·percolation)가 인과 설명.
    - ★ **전달 삼중항 + Holm constriction + Stage-E 소성면적:** 그들 = **tortuosity(pore 이온 proxy 1채널) + GeoDict σ_e(연속체=
      constriction 없는 *상한*, Bielefeld2020 계열)**.  σ_ionic·σ_thermal·명시 접촉망 **전무**.  ⚠**이온위상 반전**(그들 pore=이온
      전도체 / 우리 SE망=이온전도체) → transport 절대·부호 전이 금지, loop 방법론만.
    - ★ **MPM 진짜 소성 morphology (frame[5]):** rigid-구형 캘린더링(형상소성 없음)+CBD-shrink(부피연산) = **Varkey/Bazzoun
      과 같은 frame[1] 한계** → *제조시뮬 최전선 3편(Varkey·Bazzoun·Duquesnoy)이 다 형상소성 없음* = frame[5] 3중 독립확증.
    - ★ **Furnas dip + bimodal 12:4:1 정량** (그들 단일 CAM 상, dip 없음).
    - **DEM↔MPM 상보 프레임 [1]–[5]** (그들 단일 파이프라인, 우리 교차검증 엄밀성).
  - **ADOPT (구체 흡수 action, 우선순위):**
    1. **★★ Sobol(+Saltelli) DOE = 다음 sim batch 즉시 적용** — 우리 (AM·P:S·r_SE·P) hyper-rectangle 에 low-discrepancy 깔아
       σ_ionic close-out 이 지목한 구조 gap(CN≥7·중간두께) 균일 충전.  `active_learning_suggest.py` 에 Sobol seed 모드(explore+exploit).
    2. **★★ SISSO 를 우리 corpus 에 돌려 σ 폼 *교차검증*** — √φ_eff·CN²·√cov 류를 재발견하면 손유도 폼의 독립 확증(frame[4]).
       ⚠ SISSO `Σc_i·d_i`=단일-backbone 선형결합 = 우리가 σ_thermal 에서 *실패 판정*한 pure-power-law → **σ_thermal 은 SISSO 도
       한계 예상**(우리 "Ridge irreducible/multi-pathway" 논지 강화); σ_ionic·σ_e(단일 backbone)는 궁합 좋을 것.  Phase-3 per-metric
       엔진 후보(hand-form 과 병렬 fit, CV R² 비교).
    3. **★★ GP + GP-Hedge + 스칼라화 = Phase 3–5 역설계 loop** — 그들 Eq 3 스칼라화 채택하되 **가중치는 application 별**
       (fast-charge=τ·σ_e↑ / high-energy=density↑; 그들도 명시).  우리 metric set(σ_ionic/σ_e/σ_thermal·porosity·coverage·dip)로 확장.
       Phase-3(predict)→4(`extract_2d_microstructure.py synthesize_microstructure`)→5(layered)를 하나의 BO loop 로.
    4. **PDP + KDE + radar 해석 패널** — 그들 Fig 4(2D PDP 민감도)·5A(KDE 위치)·6(극단 radar)을 우리 webapp group-compare 에.
  - ⚠ **caveat (§10 digest):** LIB 습식·NMC111·이온위상 반전·rigid-구형·black-box·단일 CAM 상·등가중 proof-of-concept·
    Table 1 R²=0.933 표오류(CI95 신뢰)·mass loading 본문15–40 vs 실험6.7 불일치.  → **loop 방법론만 흡수, transport/역학 물리결론 전이 금지.**

- **FEM 연속체 transport 기준** 없음 (Bazzoun COMSOL 보유) — RNM↔FEM 대조틀 흡수 가치.
- **★ Bielefeld 2019 이 *앞서는* 것 (정직):** **GeoDict 성숙도**(상용 voxel 재료-연구소)·**Hoshen-Kopelman cluster
  분석**·**깨끗한 percolation power-law(β=0.41) + 입경-percolation 로그식(p_c=7.83·ln d+36.67)** + **porosity별 이상
  조성의 체계적 스윕(5/10/20%)**.  ★ **분류:** 그들 = **top-down / stochastic placement**(porosity·조성·입경=입력,
  랜덤 배치 + 사후 겹침조정; GeoDict ConductoDict/DiffuDict 계보, 단 σ PDE까지 안 가고 percolation cluster까지) —
  우리 NOVELTY.md §1 "top-down/reconstruction(필드 주류)" 열·§4 portion map **역할 A(percolation 추세 anchor)+M
  (methodology peer)**.  우리 = **bottom-up/process-physics formation**.  ⚠ 그들 *비운 칸*(σ·소성 SHAPE·dip·공정
  예측)이 우리 novelty지만, *구조-기하 분석 도구*(Hoshen-Kopelman·power-law fit)는 우리도 갖춘 것 — 흡수보다 *정당화
  근거*로 사용(우리 f_perc/percolation 지수가 그들 β=0.41과 같은 universality class).
- **다중압력 Heckel(LPSCl powder) 실측** — 우리 직접앵커 부족; Bazzoun σ-vs-P / Varkey P-vs-porosity로 보강.
- **명시적 바인더(SBR/CB/PTFE) 역학·이온저항 R_b** — Varkey/Bazzoun 보유, 우리 미모델.
- ~~**multi-contact 구속항 F_mc** (Varkey) vs 우리 18× 연화 — 같은 증상(ρ>0.7 과강성) 다른 처방~~
  ⛔ **2026-08-25 정정 (원전 Giannis 2021 digest)** — *같은 증상이 아니고 부호가 반대다*. §A 정정 블록 참조.
  ★ **대신 이 자리에 남는 진짜 공백 = 배위수 의존 접촉강성.** `ΔF/F ∝ C` (카드 §7-2·7-4):
  Hertz 도 `hooke/hysteresis` 도 **한 입자에 접촉이 몇 개인지 모른다.** 같은 겹침이라도 잘 구속된 입자의 접촉이
  더 뻣뻣하다는 물리가 **우리 DEM 에 전혀 없다.** 우리는 C 를 **전달**(σ_ionic ∝ CN²)에만 쓰고 **역학엔 안 쓴다.**
  ⇒ 새 예측(미시험): MC-stress 를 켜면 **SE-rich(고 C) 침대가 AM-rich 보다 더 뻣뻣해져 Furnas dip 의 SE-rich flank 가
  올라간다** = "dip 은 순수 기하"(frame[3]) 판정에 대한 **직교 시험**.
  ★ **이식 난이도 재평가**: 원전은 **Ansys Rocky 가 아니라 LIGGGHTS 에 구현**했고 **부록에 2-pass pseudo-code 를 공개**했다.
  `Σ l⊗f` 는 LAMMPS/LIGGGHTS 의 **`compute stress/atom`(per-atom virial)** 그 자체 = 재료가 이미 있다
  (⚠ V_p 로 안 나눔 · 부호 규약 확인 필요). 비용은 **classical 대비 5.7–6.4×**(514 입자 실측) — 우리 36k–73k 침대엔 실부담.
  ⇒ 경로 B 는 "상용/커스텀 필요"에서 **"가능하지만 부호가 안 맞아 지금은 이득 없음"** 으로 재분류.
- **항복캡 접촉**(So 2021 H-cap / Thornton–Ning p_y) — real E로 18× 연화 **제거** 가능 경로(1순위, `elasto_plastic_feasibility.md`).
  ★ **Giannis 2021 이 이 우선순위를 강화한다**: 세 처방(우리 18× 연화 / 항복캡 / multi-contact) 중 **부호가 맞고
  자유변수가 0인 것은 항복캡뿐**이다. Giannis 의 β 는 저자 표현 그대로 *"**adjustable dimensionless empirical**
  geometric prefactor … **must be carefully calibrated depending on the type of the material**"* = **우리 E_eff 와 같은
  1-파라미터 보정**(유도 아님, FEM 유도는 outlook). 단 구조는 그쪽이 낫다 — **β 는 별도 항에 격리되고 E·ν 는 실측값
  그대로**인 반면 **우리 E_eff 는 측정 물성 자리를 덮어써 하위 계산(Hertz 접촉반경·k_n·k_t·파속·timestep·Stage-E 입력)
  전체를 오염**시킨다. ⇒ 우리 연화의 진짜 약점은 "경험적"이 아니라 **"물성 자리를 점유한다"** 는 것이고, 그걸 없애는
  것은 **경로 A** 다.
  ★ **Vu-Quoc · Zhang 1999 (`vuquoc1999_elastoplastic_normal_contact_force_displacement_model`) = 그 '자유변수 0' 의 대가를 단일 접촉에서 잰 자료**: 같은 탄성–완전소성 구의
  축대칭 FEA 에 비해 Thornton (1997) 꼴 p_y = 1.61σ_Y 캡 + 직선 가지는 힘을 **51–56 %** 만 낸다 (P/P_Y 27–41 · 그 카드 §3-4) — 결손 =
  넓어진 접촉 (곡률 평평해짐 ×1.3–1.4) × 높은 평균압 (1.9–2.3σ_Y) [그 카드 §3-5 · 카드 산술].  FEA 를 따르려면 맞춘 상수 2 개 (C_a · K_c ·
  재료 · 크기마다) 가 든다 · 그 FEA 범위는 겹침 ÷ 지름 ≤ 1.6 × 10⁻⁴ (우리 SE 깊이의 1/470–1/700) ⇒ 경로 A 를 고르면 우리 깊이의
  단일 접촉 P–α (FEA 또는 MPM 단일 입자 U1) 를 먼저 잰다 — 캡 값 · 꼴 둘 다 그 깊이에서는 원문 근거가 없다.
- **비구형 입자**(Bouvard 각질 inclusion이 압밀 더 방해; Martin–Bouvard truncated sphere = SHAPE flow 없음) —
  우리 DEM·MPM 둘 다 구만 = 23년째 문헌 공통 한계(M&B2003→Varkey2026→Bazzoun2026), frame[5] 일관 확증.
- **Storåkers 소성 접촉면적** A=2πc(m)²rh (Martin–Bouvard, c(m) 0.5→1.45) — 우리 Stage-E(Tabor+volume)와 A/B 비교 거리.
- **★ Kang(Jihyeon) 2025 (bollard binder) 가 갖고 우리가 미보유 (SDCP/A3 흡수 후보):**
  - **MD hold-test(동역학 검증)** — 우리 SDCP E_bind는 single-point; 그들은 400 K NVT-MD로 "앵커가 시간축에서도
    잡아둠"(PTFE 4.2→6.6 Å 탈착 vs 계류 4.5–4.9 Å)을 시연 → SDCP-NCM MLIP MD 탈착시험 이식(A4′ 검증 ④의 계산 짝).
  - **바인더-바인더 결합 정량(Na–F −0.35 eV)** — anchored-binder↔PTFE 커플링 에너지.  우리 비교셋(VGCF+PTFE /
    SDCP-only)에 **SDCP+PTFE 콤보** 추가 시 대응 결합(술폰산/티오펜–F?)이 미계산 칸 — "앵커가 rope 필요량을
    줄인다"(그들 7:3 최적, PTFE 2→0.6 wt%) 가설의 우리 프레임 시험 거리.
  - **혼합→성능 산포 정량(STD 16.52→4.28)** = A5 dispersion-CV 실험앵커; **fibrillation 하한(0.6 wt%)** =
    `--ptfe-fibril` magnitude 앵커 — 둘 다 우리 morphology knob의 미앵커 magnitude를 잡아줄 데이터.
- **★ Han 2025 (ICEP) 가 갖고 우리가 미보유 (SDCP/A3/W2/Phase-5 흡수 후보):**
  - **z-분해 반응 균일성 실측(confocal Raman E_g/A₁g top/bottom)** — PVDF 바닥 0.84(미반응) vs ICEP 0.99(균일)
    = **Phase-5 graded-z 가 내보내야 할 관측량의 실험 원형**; 우리 layered-composite 출력에 "z별 활용/반응도
    프록시" readout 추가 시 이런 실험과 직접 접점.
  - **습식 건조 공정축(모세관응력→binder segregation→균열·박리)** — 우리 solvent 미모델(건식이라 불요하나
    습식 문헌 비교 시 이 driver 를 우리 압밀-접촉응력과 혼동 금지); Lyu2025 drying-DEM 이 시뮬 짝.
  - **binder 관능기 화학 → 접착·킬레이션·CEI 사슬**(DFT 흡착 + Mn²⁺ 킬레이션 126 vs 27 ppm + TOF-SIMS CEI
    108 vs 283 s) — 우리 coverage(기계 접촉면적)와 종류 다른 *화학* 계면축(Kang/Kim 랩 축·LZO/LNO 코팅과 동류).
  - **binder-σ → 셀 kinetics 정량 사슬(GITT D_Li·R_internal·DRT P1–P4)** — 우리 σ-솔버 밖(z₂ crossrail 계열,
    Kim2025 R_ct 축과 동류).  SDCP 논증서 "전도 binder 의 셀-레벨 이득" 인용점.
  - **사이클 chemo-mechanics(volume change + cohesive-zone 입계 박리)** — 우리 MPM/DEM은 *압밀*만, *사이클* 부피변화
    (NCA 5.9 %)·입계 균열 미모델.  그들 FEM(Voronoi + CZM damage)이 그 칸 → frame[5] *시간축* 분업으로 위치.
  - **크기-의존 파괴의 정량 driver(Li-구배 10×)** — 우리 Auerbach는 크기-의존성·Li-구배 미반영 → AM_P 입경-스케일링
    파괴로 보강(§C).  ★ 랩 핵심 = "큰 입자 깨짐" → 우리 모델이 *반드시* 반영해야 할 방향.
  - **NCA(E=175) CAM 옵션** — 우리는 NMC811(140)만.  랩 소재가 NCA → `our_dem_baseline.md §0`에 NCA 행 추가 +
    σ_e(NCA) 재보정 제안.
  - **계면 화학열화(XPS 부산물) → 균열 체인** — 우리 *전혀* 미모델.  LZO 같은 *화학* 코팅 효과(coverage=기계와 다름).
  - **EIS-TLM 사이클 시그니처(R_ion 불변 / R_int·R_w 급등)** — 우리 정적 σ엔 없는 *열화 시간축*(backlog B6 사이클-Warburg).
- **★⭐(우리-랩) Kim·Kang·Park·Lee 2025 이 갖고 우리가 미보유 — *계면/확산 kinetics* (frame[5] 의 새 빈 칸, 자매 Kang 보완):**
  - ★ **계면 전하전달 R_int(=R_ct) + 이중층 C_dl + 고상확산 Warburg(R_w/T_w/α) = 우리 σ-솔버가 *전혀* 안 잡는 칸.**
    우리 Kirchhoff/Holm 솔버는 modified TLM 의 **z₁(이온수송) 레일만** 계산 → crossrail z₂(R_ct·C_dl·Warburg)는
    통째로 우리 모델 밖. ⇒ "우리가 이걸 cross-validate" 가 *아니라* "우리가 *안 갖는* 것을 실험이 보여줌"으로 정직히.
    → `our_dem_baseline.md §4` + 여기 F 에 "**계면 전하전달·이중층·고상확산 kinetics = EIS-TLM(Kim 2025) 영역**" 명시.
  - ★ **uncoated NCM811/LPSCl R_ct = LNO-coated 의 ~20×**(62: 22.4→453.4 Ω·cm²) = 산화분해가 전하전달을 ~20× 느리게.
    **= Kang 2025 "계면분해→Li-구배→균열"(역학)의 *kinetics* 짝**(같은 황화물-계면 분해, 한쪽은 균열·한쪽은 R_ct↑).
    LNO(Kim)·LZO(Kang) 둘 다 *화학* 패시베이션 코팅(우리 coverage=*기계* 와 종류 다름). → "계면"을 랩 *공동 future 축*
    (structure-σ 우리 / mechanics Kang / kinetics Kim) 으로 명문화.
  - ★ **T-dependent σ (활성화에너지) = 우리 *미보유* 온도축 (model extension 후보).** 온도 스윕 → **E_a 서열
    R_ct(~0.42 eV) ≫ R_i,gb(~0.6 eV) > R_w > R_i,bulk**(작음); R_ct·GB 가 가장 thermally-activated(율속). ⚠ E_a
    절대값은 논문이 명시 표로 안 줌 → R(T) 3점 Arrhenius 추정(TREND-only). 우리 σ-솔버는 *상온 단일* → σ(T) =
    σ(300K)·exp[−E_a/k(1/T−1/300)] 형태로 T-축 추가 가능. (우리 σ_thermal=*열전도*지 *전도도의 온도의존* 아님 — 다른 축.)
  - ★ **modified TLM 2-BC 분해 = 우리 솔버 검증의 *방법론* 교훈:** R_int/R_i 비가 작으면(coated full-cell) 이온수송·
    전하전달 영역이 *겹쳐* full-cell 단독 분석이 오해 → **대칭셀/uncoated 병용 필수**(Morasch **2021** JES 168 080519 — `morasch2018_…` 아님 · 10-03 대조). ⇒ 우리가 실험 R_ion 을
    σ_ionic 앵커로 쓸 때 *깨끗이 분리된 셀의 R_ion* 만 쓸 것 (Bazzoun/Minnmann 이 대칭셀/full-blocking 쓴 이유).
  - **도전제 형상(0D Super P vs 1D VGCF):** VGCF 가 전자저항·R_int 둘 다 낮춤(1D 전자망 + SE-카본 계면면적↓ → 산화분해↓)
    = Lee 2025 VGCF σ_e 와 같은 결 → 우리 σ_e 도전제 형상 구분 약함 보강(우리 production = Super P 0D 가정).

- **🎤 [YMLee26-DTBL] 발표 덱이 새로 노출한 우리 공백 2건 + 저비용 흡수 1건**
  (`talks/lee2026_yonsei_dtbl_ai_electrode_digitaltwin.md` §8c–8d·§12; ⚠ **덱 등급** — 수치 인용 금지):
  - ★ **습식 DEM(슬러리 믹싱) + 모세관 가교 = 우리 DEM 접촉모델의 미보유 물리.** 그들은 **NCM/NMP/2nd solvent**
    3성분 DEM으로 *"bulk 용매와 비혼화성인 소량의 2nd solvent가 입자 사이에 모세관 구조를 만들어 CBD migration을
    억제한다"* 를 보인다(입자 간 간극에 2nd solvent 집중, 표면에 NMP). **우리 DEM은 건식 분말 압밀 전용**이고
    접촉모델은 DMT/JKR 부착 + 소성뿐 → **액상 가교 힘 항이 없다**. ⇒ ① positioning 문장을 **"DEM은 그들도 쓴다
    (습식 믹싱) / 우리는 건식 압밀 + granular constriction σ + 소성 MPM"** 으로 좁혀 재작성(현행
    `positioning_vs_geodict.md` 는 이 사실을 반영하지 않음), ② 습식/건식 공정 비교가 필요해지면 모세관 가교가
    선행 흡수 항목. **정본 미보유(ACS Energy Lett. 10 (2025) 6223-6235) → 위시리스트 1순위.**
  - ★ **OWRK 기반 work of adhesion / 계면 표면에너지 실측** — NCM·CB·PVDF × (NMP / 2nd solvent) 를
    접촉각→OWRK 로 정량. **우리 DEM 부착 파라미터는 전부 문헌 차용**이라, 이건 *우리 입력을 실험으로 고정하는
    경로*다(실험 협업 제안 소재). 같은 논문 소속 → 정본 미보유.
  - **저비용 흡수(즉시 가능):** **REV/voxel 수렴을 정확도-비용 2축으로 한 장에 보고하는 그림 양식**
    (덱 슬 19: voxel 50/75/150/300/600 nm @ domain 30³ µm + domain 15→90 µm @ voxel 75 nm + voxel수 대
    메모리/시간). 우리는 domain·voxel 선택 근거를 수치로 남기지 않는다. ⚠ 그들 절대 시간·메모리
    (~250–280 M voxel → 45–57 GB, 2.5–3 day)는 하드웨어·GeoDict 의존 → **우리 벤치마크 아님, 형상만.**

- **📌 Li(Yang) 2026 ECER 리뷰원고(심사중) — 우리 미보유칸의 가장 체계적 카탈로그 (F축 지도; digest
  `papers/li2026_sulfide_stability_review_ecer.md` §13c)**:
  - **화학 축 전체 미보유 (우리 DEM/MPM/STEP4 모두 반응항 없음):** ① 공기 — H₂S/가수분해/HSAB(H₂O 흡착 E_ad LPSC −1.63
    → O/F 치환 −1.19 eV; DFT 흡착에너지 스타일은 우리 E_bind 트랙 참고) ② 용매 — 극성/donor-number 공격(건식공정 정당화
    문헌) ③ 열 — 고유 400–500 °C ↔ NCM O-방출 200–300 °C 계면 발열(성형압→P₂Sₓ층→발열 −40–50 % 커플) ④ 전기화학 —
    LGPS 창 1.7–2.1 V·산화 ~2 V·분해 캐스케이드(LPSCl→Li₃PS₄→P₂S₅→P₂O₅·LiCl·SOₓ)·계면 3분류(안정/MCI/패시베이션)
    [116] — STEP4-v2 전압경계·SDCP 부산물 해석의 화학 맥락으로만 차용.
  - **덴드라이트·Li/SE 계면 물리 미보유:** SE 내부 핵생성(pore·GB·전자전도 시너지→CCD↓)·wedge-opening 성장[177]·
    void 진화(탈리속도>공공확산)[186,188] — Li금속·분리막 SE가 우리 도메인 밖. 단 **작동압 창 정량(void 상도[189]·Li
    변형지도→CCD[191])**은 우리 fab-vs-operating 구분의 음극판으로 인용 가치.
  - **사이클 시간축(A10)**: 리뷰 미래방향 ② "in-situ + 멀티스케일 시뮬로 동적 계면 진화" = 우리 A10(사이클 chemo-mech)
    칸의 리뷰급 수요 선언; 사이클 후 void XCT 3.95→1.19 %[161] = 그 축의 목표 데이터 스타일.
  - **SCL(공간전하층) 뉘앙스**: "SCL은 유일 원인 아님 — 화학 부산물 축적이 더 직접적"[116,133,136] — 계면 임피던스
    해석 시 SCL 과대해석 경계(우리 STEP4 ASR 해석에도 적용).
  - ★ **역방향 확인(우리가 채우는 칸):** 이 리뷰가 "구조→수송 정량"을 [140 Bielefeld·150 voxel-sim·151 압력-구조·152
    구배] 단 4편 인용으로 처리 = 239 refs 분포 자체가 **우리 DEM σ-삼중항+MPM morphology+STEP4 DFN 공백의 증명**;
    +**우리 랩 Kim2024를 ref[147]로 인용** = 우리 앵커 계보의 리뷰급 승인. 미래방향 ①(고유안정 재료설계)·④(평가 표준화 —
    두께·로딩·시험압력·사이클 조건 통일)은 우리 범위 밖이되 ④는 fab≠operating 압력구분(Doux 합류) 서사 지원.
  - ⚠ **미출판 심사중 원고(ECER-D-26-00097)** — 인용은 "manuscript under review"로만, 수치는 1차문헌 cite.

- **★★ Luan 2025 AFM — 우리 Phase-5 / 백로그 A7 이 *잘못된 물리량을 구배하고 있었다* + 미보유 목록.**
  (digest `papers/luan2025_graded_cathode_400whkg_pouch.md` §8 P-1…P-7)
  - ★★ **A7 의 노브 오정렬 (가장 큰 소득).** 현행 `extract_2d_microstructure.py --poro-grad` 는
    **porosity(z)** 를 구배한다(출처 #286 Yoo = **흑연/액체계 급속충전**). **Luan 이 구배하는 것은
    조성 φ_SE(z) 이지 porosity 가 아니다.** 두 노브는 다른 물리다 —
    porosity 구배 = *공극이 어디 있나* / **SE 구배 = *이온 도체가 어디 있나*(ASSB, 우리 소재계)**.
    ⇒ **신설 제안 `--se-grad [−1..1]`** (>0 = 분리막쪽 SE-rich = Luan positive), 규약은 `--poro-grad` 와 동일
    (**총 SE 고정** · K=8 밴드 리포트 · 마지막 pass UNGATED 폴백 · 부호 규약 y=0 집전체 / 상단 분리막).
    **검증 케이스를 논문이 다 지정해준다**:
    | 런 | φ_SE (집전체측 / 분리막측) | 출처 |
    |---|---|---|
    | exp-Ⅰ positive | **0.140 / 0.201** | 실험 93:6:1 ǀ 90:9:1 (**DERIVED vol%**, ρ 4.8/1.86/2.0 ASSUMED) |
    | exp-Ⅱ uniform | 0.171 / 0.171 | 91.5:7.5:1 |
    | exp-Ⅲ reverse | 0.201 / 0.140 | — |
    | sim-Ⅰ/Ⅱ/Ⅲ | **0.1875/0.3125 · 0.25/0.25 · 0.3125/0.1875** | **Table S1 그대로 (stated)** |
    → STEP3 로 밴드별 σ_ion·σ_e·τ, STEP4 로 반응분포·용량 → **순서 positive > uniform > reverse** 재현 여부.
    **방향·순서만 요구하고 절대값은 요구하지 않으므로 안전한 외부 앵커.**
    ⚠ **COMSOL 조성 ≠ 실험 조성**: 시뮬 평균 φ_SE 0.25·대비 0.125 vs 실험 DERIVED 0.171·0.061
    (평균 **1.5×**, 대비 **2.05×**). 그래서 시뮬의 reverse 페널티(+45 %)가 실험(+15 %)의 3배 — **두 세트를
    같은 축에 놓지 말 것**, 우리 검증도 두 세트를 **따로** 돌릴 것.
  - ★ **`--cb-grad` 의 방향 답이 생겼다 (크기는 무시할 만함).** A7 규약은 "carbon:binder optimum 은 재료의존
    (#286 gradient vs #20 uniform) → 둘 다 노출, 고르지 않음" 이었다. **황화물-ASSB 도전재 축에 대해
    Luan 이 답한다: reverse(집전체 rich), 이득 ≈2 %** (Fig 7c: 0.05/0.95 에서 1040 vs 1020 s, figure-read).
    ⇒ A7 문서에 **방향만 기록**. ⚠ 이는 **COMSOL 전용**(도전재 구배 실험 대조군 없음) → **기본값 변경 근거로는
    약함**. ⚠ 우리 `--cb-grad` 는 **carbon:binder 비**, Luan 은 **carbon:총량** — 매핑 시 바인더 축 분리 필요.
  - ★ **설계창을 ML 폐루프의 제약으로.** §3-4 표(CAM 분율 × 면적용량 → 명목용량 도달 여부:
    **1 mAh 95 % ✓ / 2 mAh 93 % ✓·95 % ⛔ / 4 mAh 90 % 천장·93 % ⛔**) + Fig 1b,c(400 Wh kg⁻¹ =
    CAM > 80 wt% ∧ 면적용량 > 4 mAh cm⁻²) ⇒ `scripts/ml_design_loop.py` 의 **feasible-region 외부 제약**.
    예측기가 "CAM 95 % @ 4 mAh cm⁻²" 를 최적으로 뱉으면 **문헌이 이미 기각한 설계**로 게이트 가능.
    ⚠ 이 창은 **σ_SE = 2 mS/cm · r_SE = 1–2 µm 조건부**(논문 자신이 명시) — SE 를 바꾸면 창이 이동.
  - **우리 미보유(그들 보유)**: 실제 사이클(50 cyc 92.9 %) · **5 Ah 파우치 스케일업** · 건식 롤프레스 층별 적층
    실공정 · **TOF-SIMS Li 공간분포 / XRD 깊이별 탈리튬화**(= 우리 STEP4 SOC(z) 의 실험 검증 수단) ·
    GITT/CV/DRT 반응속도론 분해(z₁ 이온레일만 있는 우리의 결손, Kim2025 와 같은 칸) · Si 음극 풀셀.
  - **역으로 그들이 미보유(우리 보유)**: porosity·두께·밀도 · 접촉망 σ 삼중항 · Holm 협착 ·
    퍼콜레이션/배위수/coverage · tortuosity · Furnas dip · 소성 형상변화 · 응력장 · 균열 · Heckel
    — **즉 미세구조 전체.**
  - ⚠ **인용 시 반드시 병기할 4가지**: ① **404 Wh kg⁻¹ = stack-level**(파우치필름·탭 제외; 본문 Eq (1) 은
    M_package 포함이라 **본문↔SI 불일치**) ② **404 셀은 85 %/88 % 이층**이라 91.5 % 구배 실험과 **다른 조성**
    ③ **σ_e 절대값 100× 단위결함** ④ **porosity·두께 미보고**.

- **★★ [Zhang23] (Joule 2023, `papers/zhang2023_pfib_multiscale_imaging_4d_thick_cathode.md`) — 우리가 *원리적으로* 못 하는 것의 가장 선명한 목록**
  (⚠⚠ 액체 LIB. 그래도 "무엇을 못 하는가"는 chemistry 와 무관하게 성립한다):
  - **우리에게 없는 것 5가지 (정직 목록)**: ① **실측 미세구조**(PFIB-SEM 3D 재구성 — 우리 구조는 전부 모델
    산물이다; 같은 축의 다른 사례 = `lim2025_virtual_calendering_framework` "reconstruct-then-compress")
    ② **실제 열화 관측**(균열 부피·접촉면적·CEI 두께를 **잰 적이 없다** — 우리 f_broken·A_rel·R_int(N) 는 전부
    모델/assumed-form) ③ **나노스케일 계면상의 z-분해 실측**(20 vs 5 nm 같은 값을 우리는 만들 수 없다)
    ④ **자체 전기화학 셀 데이터**(유지율·CE·전압곡선) ⑤ **세그멘테이션 실무 규약**(pore-back artifact 보정 등).
    ⚠ ⑤ 는 우리 복셀 규약 함정(SDCP 스탬프 표현부피 CL-25/33/34)과 **같은 종류의 문제**라는 점만 인식.
  - ★★ **반대로, 이 논문이 우리 novelty 를 *스스로* 증명하는 자리 (원고에 쓸 것)**: 이미징-우선 파이프라인은
    **실측 1건에 묶인다.** 그래서 **두께를 설계변수로 삼는 순간(Fig S9, 80/160/240 µm) 실측을 버리고
    "확률적으로 생성한(stochastically generated) 전극"으로 갈아탔다.** ⇒ 문장 후보:
    *"Even an imaging-first study must abandon the measured microstructure the moment thickness becomes a
    design variable — which is precisely the capability a process-physics generative pipeline supplies."*
    ⚠ **정직 조항**: 그들 생성기의 사양·검증은 **미보고**다 → **"우리 생성기가 더 물리적"이라 단정하지 말고**
    **"그들도 스윕에는 생성구조가 필요했다"** 는 사실만 쓸 것.
  - ⚠ **흡수 불가 (구조적)**: 그들 강점은 **장비**(Xe⁺ PFIB, 슬라이스당 84 s × 330 슬라이스, Avizo/INNOV 사슬)
    에서 온다 — 코드로 메울 수 없다. 대신 **협업/데이터 차용**이 유일한 경로이고, 그 경우에도 **액체계라
    우리 소재계에 직접 못 쓴다** ⇒ 우리에게 필요한 것은 **황화물 ASSB 의 동급 PFIB 데이터**다(현재 litdb 부재).
  - **흡수 가능 (즉시)**: ① 정규화 규약(균열/이차입자, 접촉면적/AM표면) ② 계면상 z-처방 형식(16구역+가우시안)
    ③ **최대 응집체 % 퍼콜레이션 지표**(§B) ④ Koponen flow-τ 계산법(우리 pore-τ 참조) ⑤ 두께 스윕 프로토콜.
  - ⚠ **그들도 못 한 것(우리와 공통)**: 열화 kinetics · 격자수렴 시험 · 세그멘테이션 불확실도 · 반복(n=1) ·
    **모델 출력의 직접 실험검증(0건)**. ⇒ "문헌 최전선도 kinetics 는 없다"는 것이 우리 assumed-form 밴드의
    **방어 논거**가 된다(면죄부가 아니라 field-level 상태 서술로).

---

- **★ Alabdali 2023 (`alabdali2023_cgmd_wet_manufacturing_ssb_cathode`) — 우리에게 없는 것 3 + 있는 줄 알았던 것 1.**
  - **① ★ 슬러리 *유변학* 보정 — 원천 없음, 그리고 이 축은 Weitze 에도 없다.**  그들은 **비평형 CGMD 로
    점도-전단율 곡선을 만들어** 자체 유변계(Kinexus) 측정과 맞춘다(**7×10⁷ step × Δt 0.001 µs = 시뮬 70 ms**,
    전단율당 ≈ 2일).  우리는 **젖은 상태를 모델하지 않으므로 이 축의 관측량 자체가 없다**.
    ⚠ 단 **일치는 20–200 s⁻¹ 평탄역 한정**이고(실험 곡선의 shear-thinning 가지 0.1–10 s⁻¹ 는 시뮬 점이 아예 없다),
    그 구간 실험 오차막대가 **±30 % 급**이다 ⇒ **판별력이 가장 낮은 곳에서 맞춘 일치**로 평가해야 한다.
  - **② 건조(용매 제거)** — CBD bead **7.5 → 3.0 µm 순간 축소**(부피 **1/15.6**) + FF 교체.  우리 미보유.
    ⚠ ASSB 주류가 건식이라 **우선순위는 낮다**(경로가 다른 것이지 뒤처진 것이 아니다).
  - **③ 공정 상류(혼합·코팅·건조조건) → 구조의 입력 축** — 우리 설계 노브는 조성·입경·압력에서 시작한다.
  - **④ ⚠ "우리에게만 없는 줄 알았던 것" 정정 — σ 실측은 *양쪽 다* 없다.**  그들은 **δ_e·τ_g 를 실험과 대조한 적이
    없고**(예측만), 우리도 **우리 침대 조성의 σ_e/σ_ion 자체 실측이 리포에 없다**(CL-34).  ⇒ 이 칸은
    **공동 공백**이며, 우리 쪽 해소 경로(Lee 2025 조성 80:17:3:0.5 로 같은-조성 대 같은-조성 침대 1건)가
    **이미 CL-46 에 적혀 있다**.
  - ★ **흡수 판단**: ①은 **ASSB 습식을 다루게 될 때만** 흡수(현재 우선순위 낮음), ②③은 **경로가 달라 흡수 불요**,
    ④는 **우리 쪽에서 먼저 닫아야 할 것**.  ⇒ 이 논문에서 실제로 가져올 것은 **유변학 방법론이 아니라
    §C-3 의 수치 목록**(SE PSD 7계급 · 상별 σ 입력 · δ_e/τ_g/formation factor · ε–압연도 3점)이다.

- **★★ PyCompact 2026 (`pycompact2025_dem_mpfem_workflow`) — 우리에게 없는 축 2개 + 잠재 결함 1개.**
  - **① 제하(unloading) / springback 을 우리는 안 푼다.**  그들은 하중–제하를 끝까지 풀고 **상대밀도를
    제하 후**(제하 중 **5 MPa** 도달 시점 규약)에 잰다.  우리는 하중 중/플래튼 정지 시점의 porosity 를
    보고한다.  ⇒ **규약이 다르다** — 문헌 절대값과 나란히 놓을 때 이 칸을 먼저 확인해야 한다.
    ★ 훔칠 형식 = **porosity–pressure 하중+제하 루프 한 장**(그들 Fig 4b).  점이 아니라 루프로 그리면
    springback 이 눈에 보인다.
    ★ (2026-11-11 보강 · 카드 §9.5 · §10) 그 루프의 값 `digitized` (Coarse / Fine): 2000 MPa 기공 4.4 / 3.3 % → 20 MPa
    10.4 / 9.2 → P ≈ 0 끝 17.2 / 16.9 % — 마지막 수직 구간 (Fine 12.1 → 16.9 %) 은 압력 0–5 MPa **한 화소 안**이라 떨어진
    펀치의 이동일 수 있다 [카드 추론 · 원문 언급 없음]; 5 MPa 규약은 그 아래 끝에서 읽는다.  Fig 4(a) · 4(b) · 본문 (85.4 %) 은
    같은 펀치 부피로 서로 맞는다 (카드의 옛 '삼각형 5–7 %p 불일치' 는 철회).  ⇒ 우리가 제하를 풀 때 (단계 6) **판독 문턱을
    결과 전에 정하고**, 응력 0 꼬리를 압분체 되돌아옴으로 세지 않는다.
  - **② ⚠ 잠재 결함 — 18× 연화는 제하 축에서 비물리적일 것이다.**  `derived(ours)` 재료의 탄성 체적 회복 P/K:
    그들 **2000 MPa / 141.7 GPa = 체적 1.4 %** (2026-11-11 정정: 옛 줄은 이 칸만 P/E = 1.2 % 였다) · 우리 **MPM**(300 MPa,
    K=25.5 GPa @ν0.49) = **체적 1.2 %** ✓ · 우리 **DEM**(300 MPa, E_eff 1.35, ν0.3 ⇒ K 1.125 GPa) = **체적 26.7 %** ⚠.
    ⇒ **우리 MPM 의 stiff-bulk(ν=0.49) 선택이 재료 탄성 회복 축에서 실재 분말과 같은 자릿수**에 있고,
    **DEM 의 연화는 제하를 풀면 무너진다**.  지금은 제하를 안 풀어 **노출되지 않은 잠재 한계**다.
    ★ (2026-11-11 보강 · 카드 §15.5) 그런데 그들 **압분체의 되돌아옴**은 2000 MPa → 5 MPa 규약 자리까지 부피 **+11–12 %**
    (하중 중 RD `digitized` · 5 MPa RD stated) = 재료 P/K 의 **≈8 배** — 저자 기전 *"elastic recovery primarily at particle
    peripheries"* (p.6) + 제하 단면의 틈 (Fig 4e/f) ⇒ 압분체 되돌아옴의 주역은 접촉이 열리는 것 [카드 추론].  ⇒ MPM 의 K 가
    맞아도 압분체 되돌아옴은 **접촉이 열려야** 맞는다 (C 절 '단일 속도장 MPM 은 제하를 원리적으로 과소평가' 가설과 같은 방향).
    ⚠⚠ **미해결 질문**: 우리 실험 앵커(**Minnmann pure-SE 10 % @300 MPa**, **Cronau overlap 11–12 %**)가
    **가압 중** 측정인지 **해압 후** 측정인지 — 후자면 우리 DEM porosity 를 **다른 규약의 값에 맞춘 것**이
    된다.  ⇒ **문헌 재확인 필요** (이 카드가 만든 질문, 미해결).
    ⛔ (2026-11-11 표지) 'Minnmann pure-SE 10 % @300 MPa' 앵커는 출처가 철회됐다 (원장 `CL-94`) — 가압 중 ↔ 놓은 뒤 질문은
    A 절 [Miss26] 항목 (순수 SE 300 MPa 가압 중 7.1–7.6 % · 다이 안 놓은 뒤 8.6 % · CL-94 후보) 이 이어받았다.
  - **③ 오픈 도구 정보**: **OpenRadioss(AGPL, 무료) = explicit 대변형 접촉 FE**.  ABAQUS 대비
    **7 h vs 5 h**(Table 3, 같은 문제·24 CPU) = **1.4배 느림이 라이선스 0원의 대가**.
    ⇒ 위 §C-⑥(소형 SE-only REV 로 Stage-E 외부검증)의 **실행 수단**이 확보된 셈.
  - ⚠ **흡수하지 않을 것**: 그들의 `MeshMatGen.ipynb` 자동메시(구 재생성 → tet)는 **LS-PrePost 포맷·GUI
    proj→k 라운드트립 해킹**에 묶여 있고, 우리는 애초에 **구를 다시 만들지 않는다**(복셀 union 으로 상을
    굽는다 — 압축된 침대를 넘기는 우리에겐 겹침 δ 가 커서 구 재생성이 **원리적으로 불가**).

- **★★★ Zunker & Kamrin 3부작 (2026-08-25) — 우리 공백 5건 + 흡수 우선순위** (카드 3장 참조)
  - **THEY LEAD (우리가 못 하는 것)**
    1. ★★★ **δ-의존 항복캡** `p_Y/Y = 1.75e^{−4.4δ/R} + 1` (2.75 → 1.0).  우리는 재하에 캡이 **없고**
       Stage-E 가 **사후에 상수 H(2.8–3.0Y)** 로 면적만 보정한다.  **우리 overlap 에서 참값은 2.08–2.26 Y**
       (DERIVED) ⇒ `A_tabor = F/H` 가 **24–44 % 과소**, σ_ionic ∝ √cov 이므로 **σ 가 12–20 % 과소**.
       ★ Jackson–Green 2005 가 **같은 방향**을 이미 지시 = **2 독립 출처** → 채택 근거 강화.
    2. ★★ **공극소멸 감지 `A_free/A_tot`** — 우리 DEM 은 "흘러들어갈 곳이 남았나"를 **모른다**.
    3. ★★ **2차 접촉 자동 생성** (상대변위 0 인데 반경팽창으로 생기고, 제하 후에도 **힘이 남는다**).
    4. ★ **제하 곡선이 저절로 나온다** (비선형 + 소성누적에 따른 강성증가까지 FEM 일치) — 우리 spring-back
       정량이 필요해지면 여기.
    5. ★ **잔류 반경응력**(실험 15 MPa) 을 재현한다 = **우리에게 없는 새 실험 대조축**.
       ⚠ 우리 RVE 는 측방 주기경계라 **벽이 없어** 그대로는 못 잰다 → 벽 있는 케이스가 필요.
       ▶ 출판본: 잔류 반경 **11.5 · 31 MPa** (RD 0.85 · 0.99) · 그들 시뮬 반경응력은 **벽 반력이 아니라 입자 응력 평균 × 부피분율**
       (p.12) → 같은 정의면 주기 RVE 에서도 '측방 평균 응력' 을 낼 수 있다 [추정 — 카드 ③ §16 (다)].
  - **WE LEAD (그들이 못 하는 것)**
    1. **2상(SE + CAM)** — 그들은 *"varying material properties as **future work**"* 라고 **명시**한다
       (2025 §2.2).  ⇒ **우리 복합양극은 그 코드로 오늘 못 돌린다.**
    2. **전달 삼중항 σ_ion/σ_e/σ_thermal + Holm 협착 + Stage-E** — 그들은 전달이 **아예 없다**.
    3. **파쇄(Auerbach) · fracture-aware Holm** — 그들 모델에 **파쇄 없음**.  LPSCl 은 >3 µm 에서 파쇄한다.
    4. **다중압력 Heckel (100/200/300/600)** — 그들은 **프로토콜 하나**(0→0.4→0)뿐이다.
       ▶ 출판본: 정점 둘 (96.5 · 297.5 MPa) + 부록 G 민감도 (1000 입자 · 8 변수 ±10/20 %) — 여전히 Heckel 형 스윕은 아니다.
    5. **porosity 를 관측량으로 낸다** — 그들은 **세 편 통틀어 porosity 수치가 0개**다.
       ▶ 출판본: **상대밀도를 보고한다** (시작 0.34 · 정점 0.85/0.99 · 제하 끝 0.82/0.95 · 진밀도 기준) — 이 항목은 출판본에 대해
       거짓 · 남는 차이 = 우리는 2 상 · 우리 재료 · 우리 기준으로 기공을 낸다.
    6. **극단 다분산 12:4:1(반경비 0.083)** — 그들 검증은 **0.25 까지**이고 거기서 이미 최악이었다.
    7. **자유형상 소성 · 내부 변형장**(MPM) — §C 의 층(3).
  - **ADOPT (우선순위순, 앞의 둘은 DEM 재실행 불필요)**
    1. **Stage-E 상수 H → δ-의존 경화곡선** (비용 ≈ 0).  ⚠ 선행: 코드가 H 를 정확히 몇으로 쓰는지 확인
       (`network_conductivity.py` 5-regime) + **구-구↔구-평면 δ 환산 규약**(동일반경이면 δ_sf = δ_ss/2;
       12:1 이면 **SE 가 겹침의 92 %** — Zunker 2025 eq 3/4, DERIVED).
    2. **`A_free/A_tot` 후처리 추가** (LIGGGHTS 덤프만으로 계산).  용도: 벌크구간 진입 판정 / coverage 의
       새 분모 / MPM `d_h/dx` 트랙과의 상관.
    3. **결정 실험 = pure-LPSCl 을 그들 LAMMPS 브랜치로** (§A 의 신설 블록에 판정선 등록).
    4. **무차원 보고 규약** `F/(E R_o²)` · `δ_o/R_o` · `p̄/Y` · `A_C/(πR_o²)` · `V/V_o` 채택 →
       우리 접촉-수준 그림을 **문헌과 직접 겹쳐 그릴 수 있다.**
    5. **위상 페널티는 우리 규약에서 *비활성*** (동일크기 삼중항 발동 문턱 **δ/R > 0.30** · ▶ 출판본 식 (9) · 각주 9 의 정확한 경계 0.328, 우리는 0.15–0.22,
       DERIVED) ⇒ *"우리 겹침은 관통형 가짜 접촉을 만들지 않는다"* 를 **정량 방어문장**으로 쓸 수 있다.
       ⚠ 반대로 **강한 다분산에서는 홈에 낀 작은 SE 가 정당한 AM–AM 접촉을 소거할 위험**이 있다
       (거리 기반 중심판정이 크기를 모름; 카드 ③ §5-3b 의 기하 계산).  **크기-인지 중심판정** 제안은
       우리 몫 = 작은 방법론 기여 후보.
  - ⚠ **파라미터 전이 3대 함정**: ① `Δγ` — 그들 450 J/m² (▶ 출판본 **900 J/m²** → 813×) 는 **유효 파괴에너지**(K_Ic 역산), 우리 DFT
    `W_ad = 1.107 J/m²` 는 **열역학** 값 (**400× 차이**) → LPSCl 은 `G_c = K_Ic²(1−ν²)/E ≈ 3.24 J/m²`
    (K_Ic 0.3, E 24; Fan 2026 §3.5) 를 쓸 것.  ② 점착 유효조건 `2a/r_Ip ≈ 1.9` (DERIVED) 로 **소규모 항복
    조건이 LPSCl 에서 경계** → 점착 분기 켜기 전 eq (49) 실제 평가 필수.  ③ δ 환산 규약(위 ①-1).
- **★★ MPFEM (Demirtas & Klinzing 2021) 이 가진 것 중 *우리 MPM 에 원리적으로 없는 것* — 정직 목록**
  (digest `papers/demirtas2021_mpfem_hollow_sphere_die_compaction.md` §7-B-3):
  - **① 느슨한 상태에서 시작할 수 있다.**  그들은 DEM 을 **다이필(초기배치)에만** 쓰고 RD 0.235 → 0.90 **전 구간**을
    연속체가 한다.  우리 scaffold 는 **300 MPa 압밀이 *끝난*** DEM 좌표(`atom_2060000`)를 씨앗으로 쓴다 ⇒
    **씨앗이 정답을 인코딩**(CLAUDE.md 2026-08-12: `solid_vol` 은 씨앗 시점 상수, MPM 의 유일 출력은 `wall_z` →
    "DEM↔MPM 일치 = validity 증명서" 는 **순환**).  **MPFEM 구조에는 그 순환이 원리적으로 없다.**
  - **② 입자 개별성 → 마찰 재배열이 *물리적으로* 존재.**  우리 18× 연화(frame[2])는 재배열·GB 미끄럼·미세파괴를
    유효탄성률에 럼핑한 **프록시**인데, MPFEM 에는 그 중 **마찰 재배열이 실제로 들어 있다**.
    ⚠ **이 논문은 "그래서 연화가 불필요하다"를 검정하지 않았다**(E/σ_y=100 한 값만, 연화 연속체와 비교 없음) →
    **우리 가설**로만 기록.  ⚠ 게다가 그들 입자는 **중공**이라 부피 순응을 공극이 담당한다 = 중실 SE 에 미증명.
  - **③ 접촉 개구(contact opening) 같은 *위상* 사건** — 좌굴로 **이미 닫힌 접촉이 열린다**.  강체 구 DEM 도,
    단일 속도장 MPM(접촉면 용접)도 못 낸다.  전달 관점에서 "역학이 접촉망 위상을 바꾸는 채널" 은 **우리 사각**.
  - **④ *진짜* 접촉면적을 직접 준다.**  그들 N.C.Area = 변형된 표면끼리의 실제 접촉면적/전체 입자 표면적.
    우리는 DEM Stage-E(Tabor+volume **cap 추정기**)와 MPM 밴드 coverage(0.13/0.26 µm)로 **간접 추정**한다.
    ⇒ ★ **Stage-E 를 문헌이 아니라 계산으로 검증할 유일한 기준선**이 MPFEM 이다.  단일접촉 기준선은 이미 보유
    (Kogut–Etsion · Jackson–Green · Mesarović–Fleck) — **빠진 것은 다중접촉·고밀도 기준선**.
    **흡수 경로 = SE 수백 개 규모의 축소 MPFEM 한 판**(생산 침대는 불가).
  - **⑤ 실물 다이 + 벽 마찰 → 밀도구배·볼록/오목 면·배출.**  우리는 **주기 RVE** 라 벽이 없다 (의도된 선택이지만
    펠릿/정제 스케일 엣지 결함은 우리 축 밖).
  - **⑥ 곡선 대 곡선 실험 검증** (Fig 11 = 압밀곡선 전체).  우리 MPM 주력은 아직 **단일점**(Minnmann 10 % @300 MPa)
    → **MPM 다압력 wallP–porosity 곡선**을 내면 frame[4] 교차검증이 점에서 곡선으로 승격 (CLAUDE.md "MPM Heckel
    sweep pending" 과 동일 항목).
  - ⚠ **반대로 우리가 앞선 축(같이 적어야 균형)**: 입자 수 **~33 k vs <2000**(그들이 자기 상한을 명시: "<60 h") ·
    **σ 삼중항 × 2 이산화**(그들 전달 0건) · **다분산 12:4:1** · 대변형에서 **요소 왜곡 없음**(격자 리셋; 그들은
    리메싱 진단 자체가 없다) · 점착 보유.
    ★ **우리 산술(derived, 낙관적 하한)**: 요소 수 선형 가정만으로도 `60 h × 16.8 ≈ 1,008 h ≈ 42 일`/케이스,
    코퍼스는 132 케이스.  다분산이면 Δt ∝ 최소 요소 크기라 **더 나빠진다** ⇒ **MPFEM 은 우리 침대에서 자릿수가
    안 맞는다** = MPM 선택의 근거.  ⚠ 이 산술은 논문의 값이 아니라 **우리 추정**이다.
  - ★ **바로 흡수할 것 (비용 소)**: **YV/TV**(비영 소성변형 material point 의 부피분율 — 우리 Σdg 로 후처리 한 줄) ·
    **KE/PE < 1 % 준정적 게이트**(그들은 RD ≥ 0.6 에서만 걸었다 → 우리는 **전 구간**으로 걸면 우위) ·
    **밀도 제어 → 응력 판독** 규약(우리 플래튼 정본이 자체 리뷰로 도달한 결론의 **제3자 선례**) ·
    **ln(RD/RD₀) 축**(초기 패킹 효율 제거 — 우리 `d_h` 접힘과 목적 동일).

- **★ A14 SWCNT sheath — 우리가 "못 하는 것"이 하나 확정됐다 (SI 전수 보강 2026-09-03,
  `papers/koo2026_swcnt_sheath_thick_electrode.md` §11.2)**: A14 `seed_sheath` 가 모사하는 sheath 의
  **실제 스케일은 vein 다발 Ø ≈ 22–47 nm · 질량수지 환산 치밀막 두께 ≈ 10.7 nm** 다 (BET Fig S30
  0.11→0.21 m²/g + 0.2 wt% 질량수지 = **우리 산술**, 논문 문장 아님 — 브래킷이지 앵커 아님).
  우리 최량 격자는 **vox 0.115–0.15 µm = 115–150 nm** 이므로 **sheath 는 어떤 격자에서도 미해상**이다.
  ⇒ **A14 σ_e 이득은 SDCP(CL-25)와 같은 "표현부피 의존" 계열**로 취급해야 하고, sheath 는 SDCP
  (Ø 0.30 µm)보다 **한 자릿수 더 작아 더 나쁘다**.  격자 스윕 + 표현부피/참부피 원장 없이는
  **A14 σ_e 이득을 헤드라인으로 쓸 수 없다** (SDCP 에서 vox 0.4→0.15 가 표현부피를 18.1배 움직였고
  이득 서열을 뒤집었다).
  - 함께 확정된 **미앵커 2건**: ① **정량 피복률(wrap_frac)이 원 논문 SI 에도 없다** — 근거는 ζ ≈ −1.9 mV,
    무작위 9입자 SEM, EDS co-localization 뿐(전부 정성).  METHODS 는 TGA 로 SWCNT 함량을 정량했다지만
    **그 데이터가 SI 에 없다**.  ② **건식 볼밀(연마 매체) 생존은 여전히 §F1** — 그 논문의 건식 경로는
    **임펠러 15,000 rpm 3 min + mortar 80 °C + two-roll mill 80 °C + roller gap 30 µm/150 rpm/80 °C**
    이고 **볼밀·매체가 아예 없다**(`ball`/`grind`/`media` 0건).  게다가 **건식 경로의 직접 분광 생존
    증거도 없다**(Raman Fig 1F 시편은 SWCNT-**wet**) = 기능적 간접 증거뿐.
  - ★ 반대로 **얻은 것**: `SWCNT_BUND_D = 50 nm` 이 BET-유도 브래킷 **22–47 nm 의 보수 상단**에 놓여
    §F1 "UN-ANCHORED" → "간접 앵커 있음" 으로 승격 가능(값은 그대로 둘 것), 그리고
    `sheath_ion_tradeoff` 의 `physical_bound = 100·wrap_frac = 100 %` 는 기하적으로 과대 —
    **점유 면적률 23–49 %** 로 재브래킷 권고(⚠ LPSCl 고체 접촉 ≠ 액체 젖음, 방향만).

- **★ F-P2 · [Cronk26] 이 열어 준 것 / 우리가 아직 못 하는 것** (2026-09-03,
  `papers/cronk2026_lis_positive_electrode_geometry_fem.md`)
  - **못 하는 것 ①: 전환형(conversion) 화학.**  우리 코퍼스는 전부 **삽입형**(NMC811/NCA)이고 입자
    부피변화는 수 % 다.  이 논문은 **입자 71–75 % · 전극 25.8 %** 다.  우리 DEM 접촉모델도 MPM 도
    **사이클 중 반경이 그만큼 변하는 상황**을 검증한 적이 없다 (A10 은 ±6 % 급 반경진동 선례).
    ⇒ 지금은 **전이 금지**로 두고, `--am-eigenstrain` 이 생기면 **첫 스트레스 테스트 케이스**로 쓴다.
  - **못 하는 것 ②: 부피 상쇄를 셀 레벨로 닫는 것.**  그들은 operando 압력으로 양극-음극 상쇄를
    **측정**했다.  우리 파이프라인은 양극 반쪽만 본다 — 음극(Li/Si) 부피 모델이 없다.
    ⇒ 백로그: STEP5 에 **음극 두께 변화(4.85 µm mAh⁻¹ cm²) 를 상수로라도 넣어** 스택압 수지를 닫기.
  - **못 하는 것 ③: cryo-FIB 두께 시계열 대조.**  우리 MPM 의 유일한 반증 가능 산출물은
    **응력-정지 두께**(플래튼 정본 rev6 §31)인데, 대조할 **사이클 중 두께 시계열**이 우리에게 없다.
    이 논문의 **26→32→32 µm (S) / 45→26→32 µm (Li₂S)** 는 그 표적으로 쓸 수 있다 —
    ⚠ 단 **AM 이 S/Li₂S 라 절대값 전이 금지**, 쓰는 것은 **프로토콜(상태별 cryo-FIB 3점)** 이다.
  - **흡수 1순위 (U1)**: `scripts/mpm3d_compaction.py` 에 **`--am-eigenstrain <ΔV>`** 추가 →
    AM 상에 등방 체적 eigenstrain 을 걸고 SE 는 J2 로 흐르게 한다.  **검증 표적 = 계면 σ_vM 이
    탄성 상한 `E·ε\*/(1−ν)` 에서 소성으로 얼마나 내려가는가** = "탄성 상한(그들) vs 소성 완화(우리)"를
    **같은 기하에서** 정량화하는 가장 싼 실험.
  - **흡수 2순위 (U8)**: STEP3 후처리에서 표면적을 **voxel 카운트 비가 아니라 µm⁻¹ 차원량**으로 낸다
    (TauFactor SA 규약).  Cronk 가 정확히 그 자리에서 미끄러졌고(참 대비 ~7배 압축), 우리는
    같은 실수를 아직 명시적으로 막아 두지 않았다.
  - **★ 문헌 확보 요청 (2건)** — 판정 근거는 카드 §12
    1. **Duquesnoy, Lombardo, Chouchane, Primo, Franco, *J. Power Sources* 480 (2020) 229103**
       (= Cronk ref 67, **생성기 원논문**).  ★ **2026-09-03 상태: 이미 확보돼 digest 진행 중**
       (정본 워크트리에 `figures/duquesnoy2020_calendering_ml_mesostructure_generator/` 7장 생성,
       카드 `.md` 는 아직 없음 — 다른 세션).  받아야 하는 이유는 물리가 아니라
       **메타데이터** — Cronk 가 안 적은 **voxel 크기·주기경계·겹침 규칙·시드·aggregate 모델**이
       거기 있을 가능성이 높고, 그것이 있어야 위 §B 의 "물리인가 해상도인가"를 **계산으로 가른다**.
       ⚠ **LIB 액체계 캘린더링** 논문이므로 **물성·τ·porosity 절대값 전이 전면 금지**, FORM/METHOD-ONLY.
    2. **Chouchane, Yao, Cronk, Zhang, Meng, *ACS Energy Lett.* 9 (2024) 4** — 이미 이 문서 §🎤 에
       "확보 1순위"로 등재돼 있던 그 논문.  Cronk 2026 의 모델링 절이 그것의 **ASSB Li–S 판**이다
       (같은 저자·같은 생성기·같은 FEM 골격) ⇒ **둘을 같이 보면 이 파이프라인이 닫힌다.**


- **★★ 2026-09-22 — [Islam26] 이 열어 준 것 / 우리가 아직 못 하는 것** (`papers/islam2026_microstructure_resolved_impedance_lpscl_symmetric_cell.md`)
  - **못 하는 것 ①: SE 층 *자체*의 미세구조(소결 neck · GB · SEI 상) 를 σ 에 넣는 것.** 우리 σ_ionic 은 복합양극 안의 SE 망만 다루고 SE 분리막 층은 균질 상수다.
    그들은 phase-field 로 neck 성장을 만들고 그 효과(고주파 절편 −14 %) 를 옴 모델로 읽는다. ⇒ 흡수 후보: 우리 MPM 소성유동 침대(SE 형상변화) 위에 STEP3 를 돌려
    **"neck(접촉면적) → σ" 의 우리 판**을 내는 것 — MPM 이 이미 가진 자유도이고, CL-81 의 "협착 미포함 상한" 라벨을 좁히는 길이다.
  - **못 하는 것 ②: 계면 kinetics 를 σ 솔브에 붙여 EIS 를 통째로 계산하는 것.** 그들 옴 + BV + C_dl 은 Nyquist 를 직접 낸다; 우리는 STEP3(σ) · STEP4(BV) · `eis_drt_ica`(회로) 가
    분리돼 있다. 통합 = **STEP3 격자 위에 BV 면 + C_dl 을 얹은 주파수 스윕** — STEP4 의 면 조립을 재사용하면 된다(새 물리 없음).
  - **못 하는 것 ③: SEI 상.** STEP3/4 에 SEI 상이 없다. Li₂S 1e-3 / Li₃P 1e-2 / LiCl 3.54e-4 S/m(2차 인용값) 와 "Li₂S 부피분율 +1.2 %p → +3.4 Ω cm²" 는 SE 트랙 축 E 의 원장 후보(§F1).
  - ⛔ 흡수하지 말 것: "GB minor"(§B 블록 — 표현 규약 산물) · 2D 스케일 카툰의 절대값 · ChatGPT 픽셀 분할(재현 불가).
- **★★ 2026-09-29 — [Hamann26] 이 열어 준 것 / 우리가 아직 못 하는 것** (`papers/hamann2026_llzo_bilayer_porosity_asr_dendrite_ccd.md`)
  - **못 하는 것 ①: Li 금속 음극 쪽 — 덴드라이트 · CCD.** 우리 STEP4 는 양극 반쪽셀이고 Li counter 칸은 비어 있다 (위 [Islam26] 블록). 그들의 사슬(계면 최대 η → Porz 문턱 → CCD)은
    재료 무관 공식이라 **계산기로만** 흡수 — 평면 Li\|LPSCl: CCD × ASR_polar = 2(RT/F) sinh(αFη_c/RT), η_c ≈ 12 mV (`song2025` K_Ic 0.17) → ASR 11.3 Ω cm² 에서 ≈1.07 mA cm⁻². 양극 계산에는 안 쓴다.
  - **못 하는 것 ②: 실구조(이미징) 미세구조 위의 전기화학.** 우리 침대는 전부 DEM/MPM 생성이다. FIB-SEM/XCT 실구조에 STEP3/STEP4 를 돌리려면 이미지 → 상 격자 어댑터가 필요하다
    (STEP3 입력이 MPM phase grid 이므로 형식은 같다). 이 논문은 조립 규약(실구조 + 인공 층 + 전극 복셀, Fig S1)과 RVE 검사(Fig S2)를 준다 — ⚠ 얇은 재구성의 **거울상 덧대기**는 따라 하지 말 것.
  - **못 하는 것 ③: STEP3 메모리 벽.** vox < 0.115 µm 는 RAM 에서 막혔다 (CL-41). 그들은 **겹치는 부분영역**을 GPU 에 번갈아 올려 푼다 (SI p.24) — 흡수 후보
    (조대격자 보정 없는 Schwarz 형은 부분영역 수가 늘면 수렴이 느려진다 · 판정은 전역 잔차로).
  - **바로 되는 것**: STEP4 발열 분해 → 계면별 ASR (식 8) · SE 전류 z-분해 + `f_ion · J/φ_SE` 기준선 · 핫스팟 통계는 최대값 대신 p99/p99.8 (카드 §8.A).
  - ⛔ 흡수하지 말 것: CCD 수치 (문턱 라벨 불일치 — §B 블록) · LLZO 문턱 · "기공률" 추세 (기공 = Li) · "ASR_polar 가 주 손잡이" 일반화.
- **★★ 2026-09-22 — [Lee26-ESM] 이 열어 준 것 / 우리가 아직 못 하는 것** (`papers/lee2026_microcrack_tolerant_bilayer_cathode_chemomech_fastcharging.md`)
  - **못 하는 것 ①: 층상(z-배치) 설계 변수.** 우리 DEM/MPM bimodal 은 균질 혼합(P:S · AM%) 이고 A7 graded-z 는 기공률 구배뿐. 그들 실증: **같은 조성 단층은 무효, 상층 10 µm 배치가 효과.**
    ⇒ **Phase 5(층상 복합양극) 의 첫 문제**로 채택 — STEP1 층별 조성 침대 → STEP3 σ 삼중항 → STEP4 3C 반응분포·CC 분율을 상층 두께 {5, 10, 15, 20 µm} 로 스윕.
    ⚠ ASSB 에선 소립 SC 층이 SE 망 CN·percolation 을 바꾸므로 액체계의 "굴곡도 병목(BLE-15/20)" 과 다른 병목이 나올 수 있다 — 그 차이가 결과다(사전 예측으로 등록할 것).
  - **못 하는 것 ②: 균열의 z-프로파일.** A10 `scripts/cycle_contact_ledger.py` 는 f_broken(N) · A_rel(N) 을 전체 합으로만 낸다. 흡수 = **z-빈 출력** → "분리막 쪽 / 집전체 쪽" 비
    (그들 3.4 / 1.2 ≈ 2.9 는 액체계 — 형태 대조만, 표적 아님).
  - **못 하는 것 ③: 입자 내부 응력장.** §C 블록 — STEP4 per-particle c(r) 에서 Δc 프록시는 지금 가능; 응력은 `--am-eigenstrain`(Cronk U1) 이 생겨야.
  - **방법 훅**: Dubarry dV/dQ 열화모드 분해(SI Note 1, 전극 SOC = α·SOC_cell + β) 를 `eis_drt_ica.py` ICA 뒤에; R1–R4 등가회로(Table S3/S4: 300 cyc 후 R3+R4 SLE 21.6 vs BLE-10 13.8 Ω cm²) 는
    `rint_cycle_traj` 의 LIB **형태** 앵커. `cycling_data_ingest.py` 게이트상 **liquid = FORM/METHOD-ONLY** — 절대값 학습 금지.
  - **★ 문헌 확보 요청**: **C. Yuan, W. Lu, J. Xu, *Energy Storage Mater.* 60 (2023) 102834** (= 이 논문 [S3]/[49], 역학 정식화 ε = ε_el + ε_ch 의 원출처이며 제목이
    **"Electrochemical-mechanical coupling failure mechanism of composite cathode in all-solid-state batteries"** = 우리 축 정면).

- **못 하는 것 (sub-particle, 2026-09-25): 2차입자 *내부* 입계 파괴.** DEM 은 AM 을 내부 없는 탄성 구로, MPM 은 동결 scaffold 로
  다룬다 → 입계 강도·입계 강성을 넣을 **자리 자체가 없다** (현재 파괴 = 접촉 δ/F 의 사후 Auerbach 분류). 첫 정량 입력 세트
  (다결정 NMC811 입계 σ_ch 745 MPa · 파괴변형률 ≈0.4 % · 집합체 E 138–165 GPa) 는 §G `[Sedl26]` 에 있다.

- **못 하는 것 (입자 분할, 2026-09-26): 입자를 실제로 쪼개지 않는다 · 강도 기준이 없다.** DEM 의 AM 파괴는 접촉별 Auerbach **분류**뿐이고
  (파편 생성·형상 변화·하중 재분배 없음), 강도 (σ = F/D²) 기준 팔이 없다. 실측 **입자 분할 하중** 앵커 (다결정 NMC811 pristine 평판 207 ± 49 /
  원뿔-구형 팁 67 ± 21 MPa, σ_F = P_f/D²) 와 우리 사다리와의 환산은 §G `[Wheat23]` 에 있다.

- **★★ 2026-09-27 — [Sankar26] 섬유를 DEM 물체로 넣은 같은 랩 선례 / 우리가 아직 못 하는 것** (`papers/sankar2026_fiber_scale_dem_carbon_felt_manufacturing.md`,
  ChemRxiv 2026 **프리프린트 · 비심사** · 탄소펠트 — **방법만** 가져온다)
  - **무엇**: LAMMPS `bpm/rotational` 결합구 사슬 (섬유 18 / 23 µm × 6 mm · 결합 = 축 · 전단 · 굽힘 · 비틀림) 로 웹 형성 → 적층 → 니들펀칭 → 캘린더링 (평판 변위제어 + 되튐) 을
    섬유 ID 를 유지한 채 잇는다.  최대 12 M 입자 · 256 코어 · 모듈당 9–22 h.  같은 랩 `sun2026` (§H-7: 섬유를 구 물성에 접었다가 σ_e 순위를 잃음) 의 방법론적 반대편.
  - **못 하는 것 ①: 섬유가 역학적으로 움직이는 DEM.**  우리 질문 [19b] ("선형 물체를 DEM 에 넣을 수 있나" — `sun2026` 카드와 같은 번호) 에 *"예, 비싸다"* 의 실례.
    우리 MPM 은 섬유 굽힘 (`--fibre-buckle`) 과 가압 정렬 (`--fibre-align` λ_z, 아핀) 을 **처방**한다 (§C 머리 한정 참조).
    비용 감각 (카드 D16, `derived`): VGCF E 100 vs SE 1.35 GPa 만으로 Δt ≈ 1/8.6, 구슬이 SE 보다 1/k 작으면 다시 1/k.
    ⬜ 흡수 = LAMMPS BPM 단일 VGCF + 구 소침대 300 MPa 평판 → 창발 버클 · A_zz 대 처방 (카드 §8 B1) — **사전등록 뒤에**.
  - **바로 쓸 것 ②: 길이가중 배향텐서 A_zz = `--fibre-align` λ_z 의 출력 기술자.**  `scripts/additives.py` `seed_fibres()` 는 등방 방향의 z 성분에 λ 를 곱해
    정규화하므로, 직선 섬유의 시작 방향 기준 닫힌 식이 있다 — 등방 1/3 · λ 0.75 → **0.26** · λ 0.5 → **0.17** (카드 D9, 09-27 적분 검산).
    런 매니페스트에 λ 와 함께 A_zz 를 적으면 처방이 **검증 가능한 양**이 된다.
  - **바로 쓸 것 ③: 가장 넓은 관통 경로의 병목 지름 + 양면 침투 기공목 PSD** — SE 상에 걸면 d_h (평균 채널 폭) 옆에 "가장 좁은 목" 기술자가 생긴다.
    판독 규칙 하나: 50 % 캘린더링에서 18 µm 섬유의 D90 214.56 → 62.55 µm (첫 25 % 에서 이미 −60 %) 인데 D_eff/D₀ 감소는 x · y · z −11 · −22 · −18 % 뿐 —
    **분포 꼬리는 수송을 정하지 않는다.**
  - ⛔ **인용 금지**: 펠트 절대값을 ASSB 수치 옆에 두는 것 (두께 461–880 µm · 공극률 87–93 % 등) · "kick-up 20 % 최적" · "경로 −65 % = 굴곡도 감소"
    (8 mm 셀에 펀치 1개일 때 최대지름 경로 하나) · "D_z > D_y" (논문이 설명하지 않음) · 면밀도 1.70 kg m⁻² (섬유밀도 ≈ 24–35 g cm⁻³ 을 함의하는 산술 모순) ·
    "국소 A_zz 0.14" (집계 단위 없음).  실험 검증 0 · SI 미첨부 · 코드 비공개 · 압력 출력 0 ⇒ Heckel 축과 접점 없음, frame[4] 교차검증 상대가 아니다.

- **못 하는 것 (층 출신 추적 층상 침대 · 제하 팔, 2026-09-27)** — [Qin26] (§A 맨 위 [Xu23] 다음 블록) 은 입자마다 층 출신 라벨을 들고 제조 사슬 끝까지 가서
  층별 공극률 · 혼합 폭 · 스프링백을 잰다.  우리에겐 두 조성 적층 침대가 없다 (`--poro-grad` = 2D 합성의 처방 · `--se-grad` 미구현) → 카드 §8 B-1
  (두 조성 적층 DEM → 300 MPa → 층별 ε (두 규약) · φ_AM · 두께 분할 · 분위수 상호침투 폭 (영 폭 대조) · 층별 응력, 같은 조성 단일 침대와 대조).
  제하 (스프링백) 팔도 없다 — MPM `--protocol` 은 servo · hold 둘뿐이고, [Xu23] 블록이 말한 release 팔은 아직 없다 (카드 §8 B-2).

- **★★ 2026-09-29 — [Eiz26] 입도분포를 *전기화학으로* 읽는 역문제 + 다입자 → 셀 회로 결합 / 우리 DEM 입도 입력 · STEP4 다입자의 빈칸**
  (`papers/eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell.md`, JES 2026 in press · **Accepted Manuscript** · 액체 LIB · **LFP 나노입자** —
  논문 약어 "MPM" = many-particle model 로 우리 material point method 와 무관 · **방법만** 가져온다)
  - **무엇**: 크기의존 regular solution (Ω(r) ← Ferguson–Bazant `Δμ_gap = Δμ_∞ (1 − L_c·3/r)`, L_c = 1/0.18 nm · Δμ_∞ 74 meV 는 문헌값) 다입자모델로
    **C/50 반쪽셀 탈리튬 곡선 하나**를 적합해 비대칭 로그정규 PSD (r_mode 34.48 · σ_left 15.10 · σ_right 7.50 nm, r_ref 60 nm) 를 얻고,
    층화 역변환 표본 N (≤ 10⁴) × 가중 w 로 Graule 등가회로 (DFN 대응) 양극 가지에 심어 26650 LFP/흑연 풀셀을 C/2 까지 RMSE < 14 mV 로 재현 (Table 3).
    **영상 검증 없음** — 절대 크기는 두 문헌 상수에 묶인다 (각 ±10 % → r_mode −9 ~ +14 %, 카드 §13-6).
  - **바로 쓸 것 ①: 연속 PSD → LIGGGHTS 템플릿 규약.** 우리 덱은 상마다 `particletemplate/sphere … radius constant` (상 내부 폭 0) 다.
    비대칭 로그정규 적합 + 층화 역변환으로 K 개 대표 반경 → 층의 수 분율을 `particledistribution/discrete` 질량분율 (∝ r³ρ) 로.
    ⚠ σ 는 r_ref 에 묶인 양이라 (같은 15.10 nm 가 r_ref 60 → σ_norm 0.248, r_ref = r_mode → 0.419) **백분위 (r10 / r50 / r90) 로 옮긴다** ·
    레이저 회절 PSD 는 보통 부피 기준이라 수 기준 p(r) 와 섞지 않는다.
  - **바로 쓸 것 ②: STEP4 poly/SC 분리는 상 라벨로.** 상 내부 PSD 에 폭이 생기면 `--am-split-um 3.5` 반경 문턱이 겹친 꼬리를 오분류한다 →
    atom type 로 가른다. 크기 의존 물성을 쓸 거면 두 값 계단보다 연속 함수 (그들의 Ω(r) 처럼) — 값은 §F1 문헌 앵커만.
  - **바로 쓸 것 ③: 입자 수 수렴 기준.** 상분리 물질은 N = 100 (실효 300) 에서 이산 분해 진동이 전압에 보이고 10⁴ 에서 무시 가능.
    고용체 NCM 은 이 진동이 원리상 없어 real_14 AM 457 개로 충분할 가능성이 높다 (⬜ 반경 층화 K-bin 대표입자 vs 전수 대조로 확인 — 새 물리 불요).
    LFP · 흑연 같은 상분리 활물질을 STEP4 에 넣으면 457 개는 진동 영역이다.
  - **못 하는 것 (우리): "전기화학적으로 활성인 PSD" 를 재 본 적이 없다.** NCM 의 크기 신호는 핵생성 간극이 아니라 확산시간 r²/D 에 있다 →
    율속 · GITT 반쪽셀 곡선을 STEP4 입자별 확산으로 역산하는 것이 대응물이고, D 와 r 이 r²/D 로만 묶이는 **식별성 벽**이 첫 과제다 (가설 · 미실행).
    DEM 설계 PSD 와 **각자 실험에 보정한 뒤** 대조하면 frame[4] 교차검증 한 쌍이 된다 (dead-AM 경고 f_AM^cc < 80 % 와 같은 물음).
  - ⛔ **인용 금지 (카드 §13 벡터 판독)**: "반경 불확도 < 5 %" (본문 환산이 전위 편차를 **전체** 간극으로 취급 — 모델 자신의 평탄부 Φ₀ + Δμ/2 기준 −8.7 / +10.5 %) ·
    "충전 RMSE < 8 mV (전 C-rate)" (Table 3 C/2 충전 7.4 ↔ Fig. 11h 11.7 · Fig. 11g 전압곡선 차 8.3 mV) · LFP 나노 수치를 NCM/ASSB 옆에 두는 것 ·
    역산 PSD 를 영상값처럼. 크기 분해능은 1/r² 로 죽는다 — r = 1 µm 에서 1 mV ↔ 1.6 µm ⇒ µm NCM 에는 이 역산 자체가 안 된다.

> 2026-10-13 추가 — `lee2026_unveiling_ptfe_dry_electrode_digital_twin` — PTFE 구조 효과 (≤ 0.2 wt%: 분산 · 치밀화 · SE 코팅 → σ_e ×2.05 · σ_ion ×1.61 실측) 는 centerline 절연 스탬프로 표현 불가 → 우리 모델로 "PTFE 있음 vs 없음" 주장은 하지 않는다.  0.5 → 1 wt% σ_e 비 실측 0.70 ↔ 모델 Q 0.840 ↔ Lee 곡선 0.44.
> 2026-10-13 추가 — `kim2026_operando_neutron_thick_nmc811_interior_hotspot` — 6 mAh cm⁻² 후막 operando 중성자: 0.5 mA cm⁻² 가운데 반응대 / 1.0 mA cm⁻² SE 계면 Li 결핍 (상대값 · 복합체 σ 미보고).  DEM 망은 유효 σ 한 값만 → 깊이 · 시간 지도 대조는 STEP4 몫.  ps45 R_ion,양극 124–189 Ω·cm² [우리 산술].
> 2026-10-13 추가 — `balasubramanian2026_rfb_electrolyte_kmc_lbm_preprint` (미심사 preprint) — 일방 결합 + 결합 가정 유효성 지표 (Pe > 1 비율).  우리 단계 결합에 그런 표시가 없다는 점을 비추는 외부 사례 (관련도 낮음).
> 2026-10-13 추가 — **★★ F-ESTAT · 정전기 (마찰 대전) 항이 없다** (2026-10-13, `papers/matsusaka2010_triboelectric_charging_powders_review.md`): 충돌당 Δq = k_c(ε₀S/z₀)(V_c − k_e q − k_b q) + 쿨롱·영상력 — 입력 V_c·k_c·z₀·k_r 전부 [미확인] → 먼저 NCM·LPSCl CPD (Kelvin–Zisman) · Faraday · blow-off (Ar).  CG 규칙이 Bo 와 다르다.
> 2026-10-13 추가 — **★★ F-PAIRW · 쌍별 W (AM–AM · AM–SE · SE–SE) 측정 앵커가 없다** (2026-10-13, `begat2004_cohesive_adhesive_balance_afm_colloid_probe` · `mohammadijam2014_inverse_gas_chromatography_review` · `deng2021_mechanical_surface_energy_tester_bond_number`): 같은 탐침 CAB 가 결합 규칙 없이 비를 준다 · IGC 는 γ^D 끼리 (같은 덮임률) · 낙하 탈착 장치는 기판에 눈멀어 불가.
> 2026-10-13 추가 — 믹서 등록에 충돌 수 Co 와 흐름층 두께 측정이 없음 (`nase2001_granular_bond_collision_number_wet_cohesion`) · 코팅 공정 (탈응집 → 부착) 을 모델이 만들지 못함 (`pfeffer2001_dry_particle_coating_engineered_particulates`) · SE 분말 안식각 · Hausner 실측 미실시 (`geldart2006_powder_flowability_angle_of_repose_tester`) · 정전기 정렬 없음 (`hersey1975_ordered_mixing_concept` · `pfeffer2001_dry_particle_coating_engineered_particulates`).
> 2026-12-24 추가 — 위 줄 "SE 분말 안식각 · Hausner 실측 미실시" 의 **외부 대신값** (`liu2025_undecanethiol_surface_lubrication_densification_lpscl_pellet_porosity`): 순수 Li₆PS₅Cl (NEI 5 µm) FT4 — 겉보기 밀도 0.560 g/mL (0 kPa) → 0.904 (15 kPa) = 압축비 1.61 [판독 · 카드 산술] · 내부 마찰각 35.7° [인쇄] · 흐름 함수 ≈2.3 [카드 산술].  탭 밀도 비가 아니라 15 kPa 로 누른 비라서 Hausner 비와 같은 양이 아니다 · 우리 가루 (입경 · 배합) 의 실측을 대신하지 않는다.
> 2026-11-23 추가 — **F-PAIRW 보탬 · 결합 규칙 감도** (`li2003_cohesive_mixing_segregation_pairwise_bond_hierarchy` [Li03]): 논지 §2-3 의 판가름 수 (SE→AM 부착이 SE–SE 응집을 이기는 γ_A/γ_S) 는 같은 크기 인자 2/(1+r) (r = R_SE/R_AM) 에서 혼합쌍 규칙만 바꿔도 산술평균 r = 0.111 · 기하평균 ((1+r)/2)² = 0.309 · min (Li03 의 '큰 θ' 규칙) (1+r)/2 = 0.556 으로 5 배 움직인다 (AM_P · AM_S = 0.250 · 0.391 · 0.625) [우리 산술] — Li03 은 min 을 근거 없이 가정 (*"simply"*) · jarray2019 실측 F_AB 는 산술평균 쪽 · 우리 B 덱은 기하평균 → 규칙을 고르지 말고 같은 SE 탐침 AFM 으로 W_AS 를 잰다.
> 2026-11-23 추가 — **F-PAIRW 보탬 · 인쇄된 경계식 + 부호 검증 · B1 = B2 (같은 Bo 비)** (`li2005_cohesive_mixing_phase_diagrams_bond_ratio_dem_validation` [Li05]): Li03 의 위계를 ℜ1 = Bo_11/Bo_12 · ℜ2 = Bo_22/Bo_12 (식 3–6) 로 접고 M 경계 (β³+β²)α/2 < λ < 2/(1+β) 를 식 (8) 로 인쇄 (Li03 카드가 그림 벡터로 유도한 식과 같다) — 혼합쌍은 여전히 min (*"simply"*) 이라 판가름 수 감도 (min 0.556 · 기하평균 0.309 · 산술 0.111 · AM_P) 는 그대로 [우리 산술] · ℜ 는 모든 쌍을 같은 배율로 키우면 변하지 않아 **B1 (Bo_SE–SE 0.21) 과 B2 (21) 는 이 상태도의 같은 점** — 다른 것은 절대 Bo (B1 = 모든 쌍 < 1 · Li05 시험 쌍 1.5–107 [우리 산술 · γ 72.9 mN/m 가정]) · 크기비 검증 하한 0.25 (*"interaction probability ratios of 16 to 1"*) ↔ SE/AM_P 0.111 (81 : 1 [카드 산술]) → 군집은 무작위 대비로 · DEM 강성 연화의 근거 인용 [33] (*"without affecting kinematic results"*) 은 근거 문헌 (`walton1993_…` = 깊은 흐름은 강성에 민감) 과 긴장 → 믹서 덱 강성 배율은 인용 대신 겹침 계약 · 민감도 팔로.
> 2026-11-23 추가 — **F-PAIRW 보탬 · 기하평균 판의 원전 = 논지 §2-3 문턱의 출처** (`figueroa2009_vdw_adhesion_mixing_segregation_bond_number_phase_diagram` [Fig09]): 같은 그룹이 Li03 · Li05 의 ℜ 틀을 **건식 반데르발스 점착**으로 옮기며 혼합쌍을 **기하평균 결합 규칙** Γ12² = Γ11Γ22 (Israelachvili · 인쇄 'Γ11Γ12' 는 오기) 로 두었다 — 작은 쪽이 가벼우면 ℜ1 = ϕ(1+β)/2 · ℜ2 = (1+β)αβ²/(2ϕ) (ϕ = √(Γ11/Γ22) · 식 25–26) · M = (β³+β²)α/2 < ϕ < 2/(1+β) (식 30) → **논지 §2-3 의 'γ_A/γ_S < 0.31 (AM_S 0.39)' 은 이 위 경계 ((1+β)/2)² (β = 1/9 · 1/4) 와 같은 식** [카드 산술] — 판가름 수 감도 표 (min 0.556 · 기하평균 0.309 · 산술 0.111) 의 기하평균 칸에 원전이 생긴다 · 검증은 DEM 텀블러 9 케이스뿐 (실험 0) · 크기비 0.5 (같은 부피 8 : 1) 에서 기본 점착 (Bo12 ≈15) 예측이 둘 빗나가고 점착 ×2 (≈30) 에서 셋 회복 → 우리 SE/AM_P 0.111 (729 : 1 · 같은 부피 기준 [카드 산술]) 은 ℜ 분류만으로 끝내지 않고 무작위 대비 군집 · 절대 Bo (B1 ↔ B2) 를 따로 본다.
> 2026-11-23 추가 — **F-PAIRW 보탬 · 쌍 점착을 자유 변수로 둔 DEM 의 빈칸 = 우리 덱의 칸** (`chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed` [Chaud06]): 정사각 우물 상수 힘 DEM 이 K_rr · K_rb · K_bb 를 결합 규칙 없이 따로 바꿨다 — JKR · 기하평균으로 묶으면 그 크기 (1 : 1.5) 에서 K_rb² = 0.96·K_bb·K_rr 인데 비균일 런은 모두 K_rr 또는 K_rb 가 0 (기하평균과 맞는 것은 K_rb = K_rr = 0 의 그림 5 하나) → **'세 쌍 모두 켬 + 결합 규칙' 상태는 시험되지 않았다** · 원문 결론 '다른 종 점착은 늘 돕는다' 는 비점착 대비로만 서고 같은 자료의 K_rb = 0 짝 대비로는 서지 않는다 [판독 · 벡터 · 카드 판정] · 정규화가 '모든 쌍 ÷ 작은 입자 무게' 라 우리 덱을 그 K 로 옮기면 AM_P–AM_P 가 SE–SE 와 비슷해 보인다 (19.1 ↔ 21.2 · 자기 무게 대비 0.011) [카드 산술] → 측정 W_AS (같은 SE 탐침 AFM) 와 함께 결과 전 등록에 '비교 기준 짝' 과 '정규화 규약' 을 적는다.
> 2026-11-23 추가 — **F-PAIRW 보탬 · 전단 (회전 세기) 축 — 쓸 상태도를 Bo_g ↔ Co 가 고른다 · 우리 크기비는 동적 이론에서 M 이 없다** (`li2006_cohesive_mixing_shear_cell_collision_number_phase_diagram` [Li06]): Li03 · Li05 의 ℜ 를 충돌력이 무게보다 큰 흐름으로 늘려 분모를 Bagnold 충돌력으로 바꾼 충돌 수 Co (식 2–3) 의 쌍 비 ℜ = Co_ii/Co_12 를 세 밀도비 구간 (식 6–11) 으로 풀었다 — ℜ 에서 γ · κ² · (du/dy)² 가 약분되어 전단율은 '느림 (Co ≫ Bo_g · 정적 상태도) / 빠름 (Bo_g > Co > 1 · 동적 상태도)' 을 고르는 스위치일 뿐이고 [카드 산술], 동적 상태도는 β ≤ 1/3 (α 1 이면 β* 0.3532 · α 0.417 이면 ≈0.341) 에서 M 이 없다 [카드 산술] → **우리 SE/AM_P (0.111) · SE/AM_S (0.25) 는 빠른 영역에서 γ_AM/γ_SE 와 무관하게 E** (B-C 도 ℜ1 ≈2.0 · 정적이면 0.556 = M) [우리 산술 · 시험 밖] — '코팅 → 분산' 효과는 느린 영역에서만이라는 rpm 가설이 나온다 · 원문 확인 = 크기비 0.33 한 값 (6c · 6d) + 0.02 rps 한 쌍 (6e +10.47 % ↔ 6c −6.54 %) · 그림 2 동적 아래 경계가 인쇄 식 (12) 가 아니라 정적 식으로 그려져 4d 의 상이 원문 안에서 갈린다 [판독 · 벡터] → 믹서 판독 등록에 흐름층 Co (κ 범위) 로 '영역' 을 먼저 적고 (B2 SE–SE Co·κ² ≈0.096 = 충돌 우세 쪽일 수 있다 · Li03 카드 §7-4) 두 상태도 분류를 함께 적는다.
> 2026-11-24 추가 — **F-PAIRW 보탬 · '따로 잰 점착 비 → 결과 예측' 은 이미 선례가 있다 (G2 를 좁혀야 한다) · 그리고 혼합 균일도와 하류 성능은 같은 축이 아니었다** (`jones2008_cohesive_adhesive_balance_carrier_dpi_performance_slightly_cohesive_optimum` [Jones08]): 짝 논문에서 같은 배치로 잰 CAB (= 응집 ÷ 접착 · 우리 판가름 수의 역수) 16 값을 같은 혼합 (Turbula 46 rpm 40 min · 일부러 저전단) · 같은 장치 (Rotahaler 60 l/min) 로 만든 16 제형의 성능과 대조한 선례 — **담체별로 묶으면** 네 담체 모두 CAB ≈ 1.07–1.16 에서 미세입자량 최대 (약물별로 묶으면 관계 없음) [인쇄 p.9] · ★ 같은 논문이 **함량 균일도 (RSD 1.41–8.89 %) 와 CAB 사이에는 관계가 없다** 고 적는다 [인쇄 p.7] ⇒ 우리 P3 ('혼합 상태 → 압축 뒤 SE 경로') 를 가정으로 쓰지 말고 고리를 직접 보여야 한다 · 우리 몫 = 무기 · 건조 · **압밀 뒤 수송 · 기계** 결과 · DEM 입력 직결 · 결과 전 등록 (이 논문은 상관계수 · 회귀 · 최적점 불확실도가 없다).
> 2026-11-24 추가 — **F-PAIRW 보탬 · 혼합물 Bond 수의 원전 + 쌍 Bo 의 분모 · 힘 법칙 규약이 판가름 수를 옮긴다** (`capece2015_multicomponent_granular_bond_number_cohesive_blend_flow_function` [Cap15]): 쌍 Bo_ij = F_ad,ij/W_ij (Rumpf 다돌기 힘 · 돌기 200 nm 가정 · Hamaker 기하평균 · 지름 · 돌기 · **무게 조화평균**) 를 표면적 몫의 곱 (무작위 접촉 확률) 으로 가중한 조화평균 Bo_Mix (식 8 · 14 · 15) 가 제약 분체 2–5 성분 혼합물의 흐름 함수 계수를 혼합물 자료에 맞추지 않고 예측했다 (AAD 0.13–1.01 [인쇄] · 이원 AAD 는 순수 끝점 제외 [판독 + 카드 산술] · 코팅 삼원 1.01 은 표 3 으로 1.37 = 재현 안 됨) ⇒ G2 ('따로 잰 표면 에너지 → 혼합물 결과') 는 **결과 = 흐름일 때 선례가 있다** → 우리 몫 = 혼합 상태 · 압밀 뒤 수송 · 쌍별 AFM · ★ 판가름 수 감도 표에 **두 축이 더 붙는다** [카드 산술 · AM_P (AM_S)]: 힘 법칙 = 매끈한 구 (R\* 이득 1.80 · 문턱 0.309 (0.391)) ↔ Rumpf 돌기 200 nm (1.08 · **0.857 (0.879)**) · 분모 = 가벼운 쪽 무게 (논지 · Fig09 · 덱) ↔ 조화평균 무게 (Cap15 · 크기비 1 : 9 에서 1.999 배 → 문턱 1.23 (매끈) · 3.43 (돌기)) ⇒ 결합 규칙 (Li03 줄) 과 함께 **돌기 크기 (AFM 지형) 를 같은 측정 묶음에서** 재고 · 쌍 Bo 분모 규약을 덱 · 등록에 적고 · Capece 쌍 Bo 를 우리 SE–AM ↔ SE–SE 판정에 그대로 쓰지 않는다 (순서가 뒤집힌다).
> 2026-12-01 추가 — **F-PAIRW 보탬 · '예측한 쌍 힘 ↔ 따로 잰 입자 탐침 힘' 대조의 선례 — 같은 표면 쌍만 · 대표 지름 규약이 Bo 를 ×16 옮긴다** (`jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm` [Jallo11] (L.J. Jallo · Y. Chen · J. Bowen · F. Etzler · R. Davé, *J. Adhes. Sci. Technol.* 25 (2011) 367–384 · 실험 + DMT · DEM 없음 · [Cap15] 의 ref [25])): 무한희석 IGC (40 °C) 분산 표면 에너지 γ^d 와 AFM 높이 RMS 로 DMT 분리력 F_ad = 2πR\*ω 를 예측하고 (R\* = AFM RMS 로 추정한 돌기 유효 반지름 · A1–A6 은 R_rms/2 로 재현 [카드 산술] · ω^d = 2γ^d = **같은 표면 쌍**), 입자를 캔틸레버와 기판 양쪽에 붙인 pull-off (RH 50–60 %) 로 따로 견준다 — 실리카 코팅 전분 DMT 2.86 ↔ 2.6 ± 0.8 nN 은 맞고 미처리 Al 은 12.9 ↔ 47.3 ± 1.8 nN (10 µm) · 9.0 ± 0.3 nN (6 µm) 으로 입경마다 수 배 어긋난다 [인쇄 표 2] · 같은 A1 의 Bo_g 가 수평균경이면 ≈2.1 × 10⁴ · 체적평균경이면 ≈1.3 × 10³ [판독 그림 6a · b] (≈16 배 [카드 산술]) · 미압밀 안식각과 체적평균경 Bo_g 의 시료 순위가 같이 간다 [판독 그림 6b].
> · 우리 쪽 [카드 추론]: 논지 §2-3 판가름 수는 **이종** 쌍 (SE→AM 부착 ↔ SE–SE 응집) 을 쓰는데 이 논문의 수치 사슬은 ω₁₂ = γ₁ + γ₂ − γ₁₂ 를 적기만 하고 이종 쌍 · 결합 규칙 · 임계비를 재지 않았다 → 판가름 수의 근거가 아니라 SE 탐침 AFM 의 **대조 방법** (예측을 먼저 적고 → 입경을 아는 입자 탐침으로 따로 잰다) 의 선례 · Bo 를 문헌과 견줄 때 대표 지름 (수평균 · 체적평균 · [Cap15] d32) 부터 맞춘다 (같은 시료에서 ≈16 배).
> · ⛔ 넘지 말 것: Al · 전분 · 동종 쌍 · 공기 · 독립 pull-off 는 A1 · A6 · A7 · 코팅 전분 넷 (A2–A5 없음) · R\* 는 RMS 에서 추정 (끝 곡률 실측 아님 · A7 은 같은 산술로 재현 안 됨) · IGC 40 °C ↔ AFM RH 50–60 % 는 서로 다른 시험 조건 · 압밀 · 탈압 없음 · 우리 판가름 수는 이 논문의 측정값 · 맞춤 계수 · 임계비가 아니다.
> 2026-11-24 추가 — **F-MIXIDX (신설) · 혼합 지수 M ≈ 1 · M > 1 의 해석 규칙 — 1 차 근거 + 우리 판독에 없는 관측량 둘** (`egermann1980_ordered_vs_random_adhesion_pseudorandom_mixture_homogeneity` [Eger80]): 미분이 운반체에 다 붙어도 붙는 수가 무작위 (Poisson) 면 시료 함량 CV = 무작위 혼합과 같다 (식 6 = 식 2 [인쇄 p.205]) ⇒ 점착 계의 혼합 최선 = 무작위 수준 (같은 시료 · 같은 무작위 기준이면 Lacey M = 1 [카드 산술]) · 무작위보다 고름 (M > 1) = '정렬 부착' (운반체마다 같은 수) 이 있어야 · 1980 년 기전 미확립 (p.203 · p.205) · 판별 = 시료 크기 의존 (무작위형 CV ∝ 1/√시료 · 정렬형 = 한 단위 위에서 크기 무관 [26] p.205–206).  ⇒ 흡수할 것: ① **AM 하나당 붙은 SE 수의 분산 ÷ 평균 (Fano)** — 원문 식 (3) 의 귀무 (= 1) · 크기별 (AM_P · AM_S) 표면적으로 나눠 · < 1 정렬 쪽 · > 1 덩어리 ② **칸 크기 사다리의 n_eff 척도 검정** (`lacey1954_particle_mixing_theory_index` §3-7 n_eff 16×16×4 3.6–3.7 · 8×8×2 11–13) — 주판정 칸은 AM_P 한 단위 크기라 '한 단위 위' 조건의 경계 [카드 추론] ③ (규칙) M > 1 프레임은 정렬 신호로 읽기 전에 칸 크기 의존 · E0 S_R² 정의 · 프레임 산포를 먼저 (B1 개발 판독 프레임 SD 0.06–0.09 · 평균 M 0.84–0.97 [우리 · 개발 판독]) · 정렬 (S² → 0) 의 M 상한 = S₀²/(S₀² − S_R²) — 09-23 층상 L 런 t₀ 의 S₀²/S_R² (`docs/reviews/mixer_layered_prereg_20260921.md` §4) 로 16×16×4 ≈ 1.50–1.55 · 8×8×2 ≈ 1.10–1.14 [카드 산술 · B1 침대 값 아님] → 격자를 넘어 M 크기를 비교하지 않는다.
> 2026-11-24 추가 — **F-PAIRW 보탬 · 충돌 수 Co 의 기하 입력 (δ/R_t) 은 가정이 아니라 측정 대상** (`khakhar1999_chaotic_mixing_granular_2d_tumbling_mixers_flowing_layer` [Khak99]): Nase 2001 이 드럼 Co = 4γ/(ρ_sλ²R³ω²)·(δ/R_t)⁴ (그 카드 L31) 에 넣은 '0.03' 은 이 논문 그림 4 (준 2D 6 mm · 반 채움 · 유리구 0.8 · 2.0 mm · Fr 1.6–6.2 × 10⁻⁴) 의 두 직선 기울기 0.024 · 0.036 의 평균 (0.0300 [판독]) 이고 원문에 인쇄된 수가 아니다 · 절편 1.1–1.9 d 때문에 점별 δ0/L 은 0.030–0.069 · 혼돈 계산은 k = 0.05–0.15 — 4 제곱이라 같은 그림 안에서만 Co 가 ×0.43–28 · 우리 드럼 (Fr 0.0827 · 채움 ≈30 % · parcel) 은 질량 보존 (식 5–7: Q0 = ωL²/2 · 원형이면 채움과 무관 · L = 자유 표면 반 길이 [카드 산술]) 상 k = 0.03 이면 층 평균 속도 1.6 m/s 라 k ≳ 0.1 로 추정 [카드 추론] → B2-U SE–SE Co·λ² 가 0.092 (k 0.03) ↔ 11 (k 0.1) 로 Nase 의 'Co ≈ 1' 양쪽에 걸친다 [우리 산술 · λ² 미정] → 믹서 판독에 흐름층 측정 (경계 = 운동 방향이 꺾이는 깊이 · δ0 · L · u · 유량 검산 ωL²/2) 을 넣고 Nase 식 29 (δ · ⟨u⟩ 직접) 로 Co 를 낸다 — 바로 위 2026-10-13 줄 '믹서 등록에 충돌 수 Co 와 흐름층 두께 측정이 없음' 의 구체판 · ⚠ 제1 저자 = Khakhar (Nase 목록 · 후보 표의 'Gilchrist' 순서 아님).
> 2026-11-24 추가 — **F-PAIRW 보탬 · 대비 0 의 기준선 — 모든 쌍을 같이 키운 점착은 회전당 혼합을 줄이고 rpm 의존을 지운다** (`liu2013_wet_cohesive_particles_transverse_mixing_rotating_drum_circulation_period` [Liu13]): 액교 점착을 모든 쌍 · 벽에 같은 γ 로 넣은 3D 드럼 DEM 에서 γ 0 → 0.093 N/m 에 회전당 k −42 % (단조 · 40 % · 15 rpm [판독]) · 회전당 k 의 rpm 의존 (마름 −18 % / Fr ×49) 이 점착과 함께 사라짐 (젖음 −3 – +6 %) — 우리 B1-U → B2-U (상대비 고정 · 모든 쌍 ×100) 는 이 대조와 같은 꼴 (균일 세기 축) 이고 U ↔ C (γ_AM/γ_SE 0.1 ↔ 1) 가 대비 축이다 → 두 축의 몫을 나눠 적고 이 논문은 앞쪽 (대비 0) 의 방향 근거로만 쓴다 · 점착 모델의 맞춤 매개변수 (S_min 5 µm · 다리 액량 몫 5 %) 가 실험 흐름에 맞춰져 있어 G2 ('따로 잰 입력 → 예측') 의 선례가 아니다 · 'Bond 수 0–약 7' 은 정의 미인쇄 (최대 모세관력 ÷ 무게면 0–13.5 · S_min 힘 + 다리 1–6 개면 γ 0.093 에서 9.6–5.5 [카드 산술]) → 문헌 Bo 와 우리 Bo_code 를 견줄 때 정의 칸 필수.
> 2026-11-24 추가 — **F-PAIRW 보탬 · 판가름 수의 분모 (γ_S) 청정 DFT 사전값과 그 정의역** (`damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0` [DAm22]): PBE0 화학량론 슬랩의 두 면 평균 표면 에너지 (111) 0.297 · (001) 0.344 · (110) 0.291 J/m² (면적 가중 ≈ 0.296 [카드 산술]) — 청정 DFT AM (garcia2017 · kim2012) 과 짝지으면 γ_A/γ_S 0.58–6.8 → 논지 P1 의 문턱 (기하 0.309 · 산술 0.111 · min 0.556) 아래가 없다 → P1 은 실제 AM 표면 γ_A 가 청정값보다 훨씬 낮다는 조건 위에 선다 · 덱은 쌍당 CED 하나라 면 · 종결 의존 γ (면 ±8 % · 같은 절단의 두 종결 ×3.7 [Pust25]) 를 담지 못한다 · DFT γ 를 JKR 에 넣으면 1 µm SE–SE Bo ≈ 7–8 × 10⁷ (덱 Bo_SE 0.21–21 과 자릿수 6–9 개 차) → 덱 CED 로 바로 옮기지 않는다 · 결합 규칙은 γ^d · γ^LW 에만 (정전 퍼텐셜 지도 = 강한 극성 → 산 · 염기 성분 [카드 추론]) · 공백 검사 G1–G4 모두 없음.
> 2026-11-24 추가 — **★ F-REGIME (신설) · 믹서 팔을 Fr 로만 적고 드럼 운동 꼴 (미끄럼 · 무너짐 · 구름 · 폭포 · 던짐) 은 판정하지 않았다 — 꼴 경계는 Fr 하나가 아니다** (`mellmann2001_transverse_bed_motion_rotating_cylinders_slumping_rolling_cascading_froude` [Mell01]): 무배플 원통 · 자유유동 단분산 층의 전이 기준식 — 미끄럼 ↔ 폭포 μ_W,c = 2sin³ε sinΘ/[3πf(1+Fr)] (식 23 · 충전율 · 벽 마찰이 주) · 무너짐 ↔ 구름 식 38 (정 · 동 안식각 차) · 구름 ↔ 폭포 Fr·D/d ≈ 2 (식 39 · 경험식 · 저자 측정은 0.09–1.7 [판독]) · 폭포 ↔ 던짐 sin(Θ+ε−90°) (식 48) — 을 우리 드럼에 넣으면 **Fr 0.0827 · 충전 0.30 = 폭포 (콩팥 꼴 표면) 꼴 창 안** (구름 경계의 1.4–7.7 배 위 · 던짐 경계 (Θ 30–40°) 의 0.23–0.42 배 · 유효 벽 μ > 0.24–0.36 이면 미끄럼 없음 · 무너짐은 Θ0 − Θ ≳ 21° 일 때만 [카드 산술 · 원문 범위 밖 외삽]) → ① 우리 판독기에 꼴 관측량 (동적 안식각 Θ · 경사 구간별 기울기 갈라짐 · 정적 안식각 Θ0 · 표면 위 이탈 입자 · 층 ↔ 벽 각속도) 이 없다 = 같은 꼴 안 팔끼리만 점착 대비 효과를 견주는 규칙을 결과 전에 적어야 한다 ② 구름 꼴을 전제한 모형 카드 (Khak99 흐름층 · Liu13 순환 주기) 를 우리 드럼에 쓸 때 꼴 확인이 먼저 ③ CGF 151.4 는 d/D 를 151 배 키워 식 39 경계를 우리 운전점 근처 (0.012–0.108) 로 끌어온다 — Fr 를 맞춰도 꼴은 보존되지 않는다 → CGF · 실입경을 바꾸는 비교에는 Fr·D/d 도 적는다 ④ rpm 공정 축은 꼴 경계 기준으로 고른다 (Fr 0.0088 구름 ↔ 폭포 걸침 · 0.0827 창 안 · 0.30 Θ < 36.1° 면 던짐 · (+ 0.13 같은 꼴 안) · 덱 Fr 밴드 밖 = `--allow-off-band`).
> 2026-10-13 추가 — 코어–셸 껍질 표현이 없다 (`nakamura2020_dry_coating_ncm_li3ps4_core_shell` σ_e −94 % · `kawaguchi2023_doe_electrode_fabrication_dry_coated_ncm_lps` 무탄소 붕괴 · `kim2024_optimal_cathode_composite_mechanical_mixing_se_coverage` 껍질 몫 최적).
> 2026-11-16 추가 — 막 · 껍질 전극을 표현할 자리가 없다 (`sakuda2011_pld_sulfide_se_coated_licoo2_composite_cathode`): PLD SE 막 ≈1–3 wt% 만으로 이온 경로가 이어지는 실측 (용량 15–65 mAh/g · SE 입자 0) 을 DEM (SE = 구) 은 경로 없음으로 · MPM (SE = 칸) 은 막이 0.35–0.50 칸이라 그리지 못한다 → 껍질을 접촉 단위 성질 (AM–AM 접점의 SE 막 전도 · 계면 저항 항) 로 넣는 설계를 결과 전에 적어야 한다 [카드 추론].
> 2026-11-16 추가 — `hayakawa2023_dry_coated_composite_particles_conductive_additives_ab_vgcf` [Hayakawa23] 에서 흡수할 것 (NCM523 · 실험만 · 값 전이 0 · 꼴 · 규칙 · 관측량만): ① **코어–셸 출발 상태의 결과 전 대조 항목** — 같은 순 조성 · 360 MPa 에서 무탄소 껍질 ÷ 막자 혼합 σ_e **0.048** · σ_ion **0.91 (유의차 없음)** (Nakamura 2020 은 σ_e ≈0.06 · σ_ion +58 % — 문헌끼리 이온 쪽이 엇갈린다) → 우리 침대에 AM 둘레 SE 껍질 (AM 한 개당 지름 0.7 µm SE ≈136 개 · 껍질 ≈0.36 µm [카드 산술]) 출발 상태를 넣을 때 망 σ_e 가 같은 쪽으로 무너지는지 (방향 · 자릿수만) ② **AM 전자 접근성 지표** — 판–판 σ_e 옆에 '판에 이어진 전자망에 붙은 AM 몫 · AM 입자별 전류' 를 같이 보고 (VGCF 가 층 σ_e 를 ×17.6 올려도 율속 · CV 는 최약) ③ **조성은 순 (net) 으로** — 건식 코팅은 투입 SE 의 37–46 % · VGCF 의 42–65 % 를 장치 벽에 잃는다 [카드 산술 · AM 추적자] ④ **탄소 자리 기하 규칙** — 껍질 두께보다 작은 CA (AB 35 nm) 는 껍질 안 · 껍질보다 긴 섬유 (VGCF 6 µm) 는 입자 사이 (정성 SEM/EDX 근거) — 우리 복셀 STEP3 처럼 탄소 셀이 AM 셀에 바로 맞닿는 표현은 이 구분을 지운다 [카드 해석].
> 2026-10-13 추가 — 공정 에너지 축이 없다 (`kawaguchi2017_dry_coating_parametric_na2so4_model_se` 선속도 · `frankenberg2025_milling_dry_processed_sulfide_cathode_microstructure` E_m · `lee2024_shear_force_dry_process_cathode_coverage` 반죽 전단).
> 2026-12-21 추가 — 밀링 뒤 AM 입도를 넣을 자리가 없다 (`nadernia2026_dry_mechanochemical_linbo3_coating_hebm_ncm811_lpscl_cathode`): HEBM 10 min 이 다결정 NCM 을 < 100 nm 로 쪼갬 (그림 4c) — 우리 D0 는 AM 을 고정 크기 구로 둔다 · 실험 짝이 밀링 전처리를 거쳤으면 '밀링 뒤 입도' 를 먼저 받는다 (값 0 · 정성).

> 2026-10-13 추가 — `gandla2026_layered_cathode_degradation_diagnostics_review` — 실용 조건 (≤ 2 MPa · > 4–6 mAh/cm² · 파우치) 에서 검증된 코팅 없음 · 한 셀의 임피던스 성장을 기계 · 화학 몫으로 나눈 연구 없음 — 우리 R_int(N) 로 모델 안 배분은 가능하나 A10 은 가정 형태 · 운전 적층압 경계조건 없음 · 롤 압착 (그림 10) 은 일축 DEM 밖.
> 2026-10-13 추가 — `kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation` — 결합 (bond) 과립 · PTFE 섬유/막 형태 · 첨가 순서 (AM + 바인더 먼저 → 탄소) 를 DEM · STEP3 가 표현 못 함 · 사이클 균열 원장 (A10) 이 압밀 공정 균열 (Auerbach 파괴 분율) 을 t = 0 초기 조건으로 받지 않음.
> 2026-10-13 추가 — `pan2026_thesis_rate_capable_energy_dense_cathode_composites` — 같은 LMR 의 GITT D 가 도전재 · 밀도로 10⁻¹²–10⁻⁸ cm²/s · ≈3.0 V 골이 압축 · 혼성에서 사라짐 → 문헌 GITT D 를 STEP4 D_s 로 쓸 때 전극 퍼콜레이션 상태를 함께 기록.
> 2026-10-13 추가 — 입자간 고상 Li 확산 (접촉을 통한 선리튬화) 경로가 없다 (`lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode` FEM: 전해질 없이 바닥 Li 에서 흑연 SOC 가 26 µm (영역의 52 %) 까지 [판독] · 접촉 저항 없는 메시 · 물성 미기재) — STEP4 는 입자별 독립 구형 확산 · 접촉망 AM–AM 접촉 면적을 Holm 꼴 확산 전도도로 옮길 후보.
> 2026-10-13 추가 — PTFE 환원 분해 = Li 소모 항이 없다 (`lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode` XPS: Li 접촉면 C–F₂ → LiF) — STEP3 PTFE 는 불활성 절연 (CL-60) · 양극 전위에서는 무관 · PTFE 건식 음극 (ASSB 음극 복합체 포함) 에서는 Li 재고 항.
> 2026-11-16 추가 — PTFE 환원의 **전위 · 크기** (`han2024_fec_mitigates_ptfe_decomposition_dry_thick_graphite_anode` [Han24] · 액체 LIB 흑연 반쪽 셀): 첫 리튬화 CV 0.3–0.55 V 봉우리 (2 · 3 번째 사이클엔 없음 [판독]) · 비가역 107.6 mAh/g · ICE 75.7 % → FEC 10 wt% 로 87.2 % (비가역 ≈51.0 [카드 산술]) — 식 (1) (C₂F₄ 당 Li 4 개) 으로 Li 재고 상한 Q ≤ 1072 mAh/g × w_PTFE [카드 산술] = 3 wt% 에서 흑연 기준 ≤ 33.5 mAh/g 로 관측 차 56.6 의 59 % 까지만 → FEC 효과 = 'PTFE 보호' 만이 아니다 · 우리 STEP3 PTFE 불활성 (CL-60) 은 양극 전위에서만 · ASSB 음극 복합체 · 분리막 PTFE 는 이 상한식을 Li 재고 · R_int 원장에 결과 전 등록 · A10 #31 의 30 사이클 감쇠꼴 근거는 아니다 (음극 쪽 분해 = 첫 리튬화의 일 · `schmitt2026_*` §8-3 과 같은 결론).
> 2026-11-22 추가 — PTFE 환원을 줄이는 **공바인더 · 계면 상** 항도 없다 (`lee2025_pvp_ptfe_binary_binder_dry_thick_graphite_anode` [LeeJ25] · 액체 LIB 흑연 반쪽 셀): PVP 0.5 wt% 로 비가역 48 → 24 mAh/g · ICE 85.1 → 92.4 % (VC + FEC 전해질) 인데 F 없는 LiClO₄ · FEC 없음 대조에서는 PTFE 부산물 면적 비 56.7 ↔ 52.2 % 로 거의 같다 (FEC 전해질에서는 68.6 ↔ 50.9 %) — 원문도 *"cannot be addressed entirely without an electrolyte additive that forms LiF-based SEI species"* (p.7) ⇒ PTFE Li 소모는 바인더 조성만이 아니라 먼저 덮는 계면 상 (SEI · 코팅) 의 함수 · [Han24] 상한식을 대면 비가역 차 24 mAh/g = PTFE 3 wt% 전량 탈불소 상한 (흑연 기준 33.5) 의 72 % [카드 산술 · 그림 2c 의 g 기준 미기재] · STEP3 PTFE 불활성 (CL-60) 은 양극 전위에서만 — ASSB 음극 복합체 · 분리막 PTFE 를 다루면 결과 전 등록 칸.
> 2026-11-22 추가 — 바인더 **막 (표면 덮임)** 항이 없다 (`kwon2024_low_resistance_dry_ptfe_lfp_thick_electrode` [Kwon24] · 액체 LIB LFP 양극 · 97 : 1 : 2): 같은 조성에서 PVDF (습식) 는 BET 비표면적을 LFP 분말 11.6 → 9.5 m²/g 로 줄이고 TEM 에서 LFP 표면을 덮는데 PTFE 섬유 (건식) 혼합 분말은 11.9 — STEP3 PTFE `centerline` (중심선 한 셀 절연 · 표면 코팅 없음 · CL-60) 은 섬유화 PTFE 쪽과 같은 방향 (정성 · 측정은 분말) · 덮임이 기공 쪽 tau2 (≈8.8 ↔ ≈1.7 [판독]) · R_ct 를 바꾸는 크기를 담을 자리는 없다 (우리 계 = 건식 PTFE 라 당장 해당 없음) · 같은 논문 SAICAS = 바인더 깊이 분포 관측량 (습식만 깊이 따라 ≈12 % ↓ · 건식 균일) — 우리 침대는 바인더 깊이 분포를 균일로 둔다 (건식 계와 맞는 가정 · [카드 추론]).
> 2026-10-13 추가 — `kissel2026_mechanofusion_derived_cathode_composite_microstructures_scalable` — 5–162 nm SE(+CB) 껍질과 그 형성 (형상 소성) 은 우리 DEM 구 · STEP3 복셀 (0.15–0.4 µm) 해상도 밖.
> 2026-10-13 추가 — `kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode` — 입경 → PTFE 형태 (섬유 vs 막) 의존을 우리 모델이 못 낸다 (DEM 강체 구 · MPM SE J2 · STEP3 centerline 고정 스탬프) · 단일 'PLP' 대신 DEM 상별 접촉 압력 분포를 바인더 기준에 겹치는 일은 후보 과제.
> 2026-10-13 추가 — `kim2012_lno_lco_surface_energy_morphology_dft` — 면별 γ 차 (LNO (003) ↔ (012) ≈6 배) 를 담을 자리가 없다 — AM 은 면 없는 구 · 쌍당 CED 하나.
> 2026-10-27 추가 — `meng2026_phase_inversion_binder_ultrathick_zn_iodine` — ⛔ 수계 액체 · 전환 (Zn–I₂) 후막 — 상전환 (NIPS · 바인더 PES–PVP 가 기공 형성제 겸) 1.5 mm 자립 활성탄 양극 · 0.7 → 2.0 mm 에 면적 용량 +11 % · CE 86 → 99 % (`figure-read`) = 두께가 용량이 아니라 가둠 · CE 를 산다 · 후막을 가능하게 한 것은 기공을 채운 액체 σ 67.79 mS/cm (20 °C) 와 고상 확산 없는 전환 반응 → 황화물 ASSB 후막 설계 근거로 옮기지 않는다 · 기공률 · τ · σ_e 미측정이라 §J 에 넣을 값 0 · PES vs PES–PVP 대조가 화학과 미세구조를 같이 바꾼다 (PVP 이득이 전류와 함께 1.03 → 1.25 배 — 수송 효과 꼴 [우리 산술]) · 우리 공정 목록에 없는 경로 (습식 상전환).
> 2026-10-27 추가 — `zhou2026_gyroid_structural_electrolyte_stiffness_ionic_tradeoff` — ① σ 를 z 로만 푼다 (`solve_sigma_z`) — 설계 이방성에서 방향차가 κ ≤ 4.0 · E ≤ 20.5 (공극 60 %) 라 압밀 (z) 이 만든 면내 σ_x · σ_y 와 강성 이방이 미측정 ② 복셀 격자 선형 탄성 주기 균질화 (C_eff · 단위 변형 6) 가 없다 — 압밀 침대의 이방 탄성 텐서 기준값 [제안 · 접촉 완전 결합이라 상한 쪽].
> 2026-10-27 추가 — `wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn` — ① 압축된 침대의 **선형 탄성 균질화 판독** (K · E · G) 이 없다 — 복셀 FE 한 번으로 나오는 양이고 정본 `song2025_porous_argyrodite_modulus_fracture_toughness` (다공 LPSCl 펠릿 벌크 E 4.7 GPa) 가 frame[4] 표적이 된다 (제안 · 미실행 · 가장 작은 길 = 스칼라 Moulinec–Suquet 균질화기 `scripts/fft_homogenize.py` 에 4 차 Green 연산자를 넣는 확장 · 복셀 완전 결합 판은 실측보다 단단하게 나올 것 — 그 차가 접촉 유연성의 정량값) ② 구조 예측기 중첩 CV 의 바깥 폴드가 무작위 순열 (`scripts/ml_design_structure.py:273–278`) — 설계점 (시드 가족) 묶음 폴드가 없다 (이 논문은 공간 묶음 분할로 누수 −0.007 을 따로 쟀다) ③ 이 논문의 교훈 = φ 이차식 (3 매개변수) R² 0.905 > GIN GNN 0.880 · 혼합 0.917 — 대리모델의 몫은 조성 잔차 분산의 ≈13 % [우리 산술] = 우리 "법칙이 σ · ML 은 구조 입력" 분업의 외부 확인.
> 2026-10-27 추가 — 혼합 중 껍질 형성 (SE 전단 소성) · 공정 온도 (100 °C 혼련 · 5 °C 냉각) · 크기별 피복 (같은 MF 에서 8.7 µm 만 입혀짐) 을 담을 자리가 없다 (`wolf2026_extruder_vs_batch_mixing_core_shell_dry_sulfide_cathode`) — 첫 대리 후보 = 믹서 DEM 의 쌍 · 크기별 사건당 소산 에너지 분포 (제안 · 미등록).
> 2026-11-02 추가 — `tovar2026_cold_spray_cathode_composite_dem_plastic_elastic_bond` — 입자 **분할 (파편)** 을 실제로 내는 결합구 응집체 DEM (Potyondy–Cundall 결합 파단 · `Fig. 7b` · `Fig. 14b` 에 떨어져 나간 구) — 우리 Auerbach 는 분류만. 단 이 논문 설정은 NMC 강도/항복 = 860/9.3 MPa ≈ 92 라 식대로면 법선 파단 불가 (σ_b^max ≤ ≈27 MPa, 우리 산수) → 흡수하려면 강도 · 항복을 입자 분할 실측 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem`) 에 먼저 묶을 것. 고속 충돌 · 분사 퇴적 (냉간분무) 공정 축도 우리에게 없다 (우리 = 준정적 압밀만).
> 2026-11-06 추가 — `schmitt2026_chemomech_stability_dry_cathode_separator_sheets` — 못 하는 것 셋: ① PTFE 섬유 망의 기계 결속 (사이클 중 접촉 유지 — 저자 결론의 중심) ② **분리막 쪽** PTFE 저전위 환원 (6(CF₂) + 12 Li⁺ + 12 e⁻ → C₆ + 12 LiF · 비정질 C 가 전자 경로를 더해 SE 분해를 부른다는 서술 · Li‖SE‖Li 24 h 저항 증가 시트 > 분말 [판독]) — 우리 #31 (`scripts/cycle_contact_ledger.py` `--ptfe-bridge` · 기본 끔) 은 **양극 쪽** 브리지 hold 의 defluorination 감쇠 (τ 30 사이클 · ASSUMED-FORM) 만 갖는데, 이 논문의 양극 ToF-SIMS 는 PTFE 비분해 (CF₃⁻ 소폭) → 양극 쪽 기본은 감쇠 없음이 이 자료와 맞는다 ③ 계면 면적 ↔ CEI 성장 결합 (시트 CEI 가 접점이 아니라 양극 전체로 퍼진 망 · ToF-SIMS 정성).
> 2026-11-06 추가 — `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` — 못 하는 것 셋 (그들 모델도 못 하는 둘 포함): ① 등방 (hydrostatic) 압축 — 우리 DEM · MPM 은 z 판 하나 · 그들 DEM 도 x · y 주기 + z 변위뿐 (같은 그룹 LIGGGHTS 등방 선례 = `dem_mechanical_stresses_ssb_electrode_cycling` · 그 논문은 이 카드 논문이 인용하지 않는다) ② 온간 (80 °C) 물성 — 우리 DEM · MPM 온도 인자 0 (`docs/temp_pressure_capability.md` §4) · 그들 DEM 도 온도 의존 물성 없음 ③ 사이클 중 AM 고유변형 ↔ 전기화학 양방향 결합 (응력 의존 μ · E_eq) — 우리 STEP4 는 역학 결합 없음 · MPM A-1 `--cycle-deform` 은 충전 상태 하나의 기하 · A10 장부는 접촉 개구 후처리.

> 2026-11-09 추가 — 강체 + 무른 혼합 압밀 3 편 (`cardenasbarrantes2020_…` · `cardenasbarrantes2021_…` · `cardenasbarrantes2022_…`) 에서 흡수할 것 — [DEM 우선 (수영)] 재설계 **공통 관측량 세트**: φ(P) (느슨한 출발 → φmax 포화) · φmax(κ) · K(φ) 발산 위치 · Z − Z0 = ξ(φ − φ0)^α (정의되는 후보만) · 접촉 길이 / 피복 vs (φ − φJ) (2022 실험: 선형 · κ 무관) · 비구형도 vs P · 입자 내부 변형 평균 · 폭 (C_c 전이 · κ 별 cut-off).  ★ **단일 입자 상자 시험을 단위 시험으로** (2D: φp,0 = π/4 → 로그 포화, b ≈ 0.14, 메시 92 → 968 무관 — 3D 판은 φp,0 = π/6, 소성 SE 면 P/σ_y 축) — 후보마다 먼저 통과시키고, 출발 패킹의 φ0 · Z0 · 겹침 (≈ 0) 을 결과 전에 기록 (2021 학회판 Table 1 형식: 2D φ0 0.805–0.815 · Z0 3.3–3.7).  ★ **새 런 0 으로 바로**: D0 (LIGGGHTS) 압축 궤적의 배위수–기공률로 지수 α 적합 · DEM/MPM φ(P) 를 φmax 남긴 Heckel 로 재적합.  확보 후보 (litdb 미보유): Cantor et al. PRL 124, 208003 (2020) · 3D 판 Soft Matter 18, 312 (2022) · 오각형 PRE 103, 062902 (2021) · 실험 학회판 EPJ Web Conf. 249, 05004 (2021) · 2022 Letter 의 SM.  (갱신 2026-11-10: 3D 판 = `cardenasbarrantes2022_soft_spheres_3d_compaction_nscd` 카드 있음 · 2022 Letter 의 SM = `cardenasbarrantes2022_soft_hard_grains_compaction_experiment_dic` 에 반영 — 남은 미보유 = Cantor PRL · 오각형 PRE · 실험 학회판 (셋 다 inbox 에 PDF · 카드는 따로).  같은 날 뒤이어: Cantor PRL = `cantor2020_compaction_model_highly_deformable_particles` 카드 있음 → 남은 미보유 = 오각형 PRE · 실험 학회판.)

> 2026-11-09 추가 — ★ **입자 간 접촉 MPM (후보 A′)** — 우리 MPM 은 단일 속도장이라 SE–SE 미끄럼 · 분리 · 배위수 · 입자별 곡률 · 제하 시 접촉 열림을 못 낸다.  2D 선례 = [Nezamabadi22] (다중 격자 + CD) ·
> [Nguyen17] (μ 0 / 0.5).  3D · 강체 AM 혼합 · 우리 규모 (SE 3.3 만) · 비용은 미시험 (입자별 격자 수 → "장 색칠" 같은 설계가 필요할 것 — 우리 추론).

> 2026-11-09 추가 — ★ **입자 간 접촉 MPM (후보 A′) 의 원전 2 편** — [Bardenhagen00] (알갱이별 장 ↔ 질량중심 장 · Coulomb · 자유 분리 · 구름) · [Bardenhagen01] (견인력 분리 = 제하 · γ 안정화 · 3D 회귀 시험).  우리 MPM 은 단일 속도장이라 SE–SE 미끄럼 · 분리 · 구름 · 제하 시 접촉 열림을 못 낸다.  선행 점검 (GPU 불요 · 우리 추론): real_14 씨앗을 알갱이별로 P2G 해 노드당 물체 수 (≥ 3 비율 = 2001 의 N ≤ 2 가정 위반) · 색 수 K 를 재고, 입자 번호 승계 (Ⓑ) 를 A′ 의 선행 조건으로 묶는다.

> 2026-11-10 추가 — ★ **강체 결합 MPM (후보 A · A′-0) 의 알고리즘 원전** — [Hu18] (`hu2018_mls_mpm_cpic_two_way_rigid_coupling` · 우리 MLS-MPM 이산화의 원전이기도 하다).  우리 MPM 이 못 하는 것: AM 이 SE 에 밀려 움직임 (지금은 얼린 마스크) · 판 / 벽 / AM 표면의 마찰 · 판 분리 규칙 (판 = 법선 양방향 고정).  흡수할 것: 경계 투영 식 (25) (sticky / slip / separate + μ) · 비호환 노드 몫의 강체 임펄스 · 유령 속도 · 벌칙력 — 우리 코드는 그 임펄스 (`wallf` · `amf_dn/up`) 를 이미 재고 버린다 (우리 코드 판독).  그 논문이 **주지 않는 것**: 힘 · 토크 전달의 수치 검증 · 고압 준정적 시연 · AM–AM 접촉 (외부 강체 해법) · 강결합 · 16 개 넘는 강체의 저장 (카드 산술) · 좁은 틈 (저자 명시 한계) · 변형체끼리의 접촉 (A′).  ⇒ A 의 단위 시험 표적 (구 압입 · 좁은 틈 · 정지 부력) 은 접촉역학 카드에서 가져온다.

> 2026-11-10 추가 — `cardenasbarrantes2022_soft_spheres_3d_compaction_nscd` 에서 흡수할 것 (11-09 줄의 "확보 후보" 가운데 **3D 판 반입**): ① **2D 결과를 3D 값으로 읽지 않는다는 원문 근거** — 같은 저자 · 같은 틀인데 작은 변형 접촉 법칙이 2D 선형 → 3D Hertz (3/2 제곱) 라 **압밀 식의 꼴이 바뀐다** (p. 319 *"…depends on the dimensionality"*).  차원을 넘는다고 한 것은 Z 지수 1/2 · 형상 지수 ≈ 2.5 뿐이고 계수는 다 바뀐다 (Z 계수 5.1 → 8.5 · Γ 4 → 4.4 · φ0 0.81 → 0.50 (벽 상자) · φmax 0.96–0.99 → 0.95–0.965).  ② **새 런 0 관측량 추가**: D0 (LIGGGHTS) 압축 궤적에서 Γ = ε ÷ ⟨δ/d⟩ 와 Z − Z0 ∝ (φ − φ0)^α 의 계수 (3D 값 4.4 · 8.5 는 탄성 · N ≤ 100 벽 상자 값이라 기대값으로 쓰지 않는다).  ③ **3D 소형 기준 문제** (구 50 · 100 개 · 마찰 없는 벽 · μ 0.3 · ν 0.495 탄성 · 등방) = 후보 A′ · C 의 코드 검증용 (보정 아님 · 견줄 자료는 판독 ±0.01 · 원저자 수치 파일 아님).  ④ 구조 관측량 (Z(φ) · Γ) 은 Hertz DEM 과 NSCD 가 같은 선 위에 있다 (그림 3b · 4) — **후보 판별은 σ(φ) 로** ([Nguyen17] 의 "Φ(ε) 는 방법을 못 가른다" 와 같은 교훈).  ⑤ 작은 3D 계 (한 변 ≈ 3.7–4.7 지름) 의 φ0 0.50 · Z0 3.5 는 벌크 (같은 논문이 인용한 하이드로겔 구 실험 0.65 · 7) 가 아니다 → 3D 소형 시험은 실험 기공률 보정에 쓰지 않는다.  ⛔ 탈압 · 소성 · 강체 혼합 · 크기비 없음 — 그 근거로 쓰지 않는다.

> 2026-11-10 추가 — `cantor2020_compaction_model_highly_deformable_particles` 에서 흡수할 것 (11-09 줄의 "확보 후보" 가운데 **PRL 원전 반입**): ① **새 런 0 관측량**: D0 (LIGGGHTS) 압축 궤적에서 K(φ) = φ dP/dφ 와 Z − Z0 ∝ (φ − φ0)^α — 접촉 법칙이 포화 근처의 강성 발산을 내는지 (이 논문에서 접촉 변형 닫음은 0.5E → 1.3E 로 평평하고 측정은 0.3E → 21E · 판독).  ② **U1 = 국소 법칙 시험**: 입자 하나의 압축 곡선 Pp(φp) 에 배위수를 곱해 다체 압력을 다시 쓰는 틀 `P ≡ (Zφ/2π)Pp` 는 재료 모델과 무관한 비교 언어 — 단 식 (3) · (4) 는 유도가 아니라 그림에 붙인 척도화이고 판독으로는 0.45–1.35 배 안에서만 맞는다.  ③ **M0 적합 형식**: φ0 · φmax 를 둘 다 남기고 계수가 φZ(φ) 를 따라 변하는 로그 꼴 (우리 Heckel 은 φmax = 1 고정판).  ④ **2D 식을 3D 로 옮기지 않는 근거가 원전 안에 있다**: 단일 입자 법칙이 jammed 에서 유한한 기울기 (Kp ≈ 0.44–0.55E · 카드 산술) 를 갖는 것은 원판 접촉의 성질 — 3D 판이 √(φ − φ0) 인자를 넣은 이유.  ⑤ **출발 상태를 적어 둘 것**: 이 논문은 φ0 · Z0 를 인쇄하지 않아 자기 식을 글만으로 다시 계산할 수 없다 (반면교사).  ⛔ 탈압 · 소성 · 강체 혼합 · 3D · 실험 대조 없음 — 그 근거로 쓰지 않는다.

> 2026-11-10 추가 — `cardenasbarrantes2021_soft_pentagons_compaction_micromechanics_nscd` 에서 흡수할 것 (11-09 줄의 "확보 후보" 가운데 **오각형 PRE 반입** → 남은 미보유 = 실험 학회판): ① **새 런 0 관측량 넷** (D0 · LIGGGHTS 압축 궤적): 재배열 지표 (일축 판이면 균질 일축 변형의 속도에서 벗어난 각 — 정의를 결과 전에 적는다) · participation number Γ · 입자 응력의 상대 표준편차 (Love–Weber) · ⟨δ/d⟩ ÷ 판 변형 (이 논문의 ε_ℓ/ε — 본문 1/4 · 판독 0.21–0.30).  ② **후보 비교의 마찰**: 재배열과 모양 차가 μ 0 ↔ 0.1 사이에서 가장 크게 변한다 → 마찰 0 을 기준으로 삼지 않고 · 후보마다 같은 마찰 값을 결과 전에 적고 · 단일 속도장 MPM 은 "미끄럼 없음" 으로 따로 표기한다.  ③ **출발 상태 기록**: 이 논문은 φ0 를 모양마다 하나만, Z0 는 문헌값 (≃ 4) 만 적어 식 (11) 을 글만으로 다시 계산할 수 없다 (그림의 선은 Z0 3.1 / 3.6–3.7 · φ0 0.826 (마찰 0 오각형) · 판독 맞춤) — PRL 판 줄 ⑤ 와 같은 반면교사.  ④ **M0 닫음의 선택지**: 닫힌 꼴의 계수를 작은 변형 쪽 기울기에 묶으면 상수가 하나 줄지만 포화 위치와 강성이 φmax 한 값에 묶여 마찰에 따라 어긋남의 부호가 바뀐다 (선 ÷ 자료 1.1–1.4 ↔ 0.85–0.95).  ⑤ **2D 대조 자료**: 원판 · 오각형 × 마찰 다섯의 φ(P/E) · K · Z · θ̂ · Γ (그림 폴더 `digitized.csv` 1,318 행 · 판독) = 단계 3 (2D 에서 접촉 표현만 바꿔 견주는 시험) 의 외부 대조 (보정 아님 · 꼴과 순서만).  ⛔ 탈압 · 소성 · 강체 혼합 · 크기비 · 3D · 실험 대조 없음 — 저자가 남긴 과제가 바로 크기비다 (*"stronger coupled effects between applied pressure, particle rearrangement, and particle size ratio"*).

> 2026-11-10 추가 — `vu2019_soft_grain_compression_beyond_jamming_dic` 에서 흡수할 것 (같은 장치의 선행판 · 2022 Letter 가 "[12] 를 보라" 로 넘긴 **접촉 판정 원문**): ① **접촉 = 근접 ∧ 하중 증거** — 두 경계가 0.5 mm (작은 지름의 2.5 %) 보다 가깝고 그리고 경계 1.5 mm (7.5 % d) 안의 \|𝒞 − 1\| > 0.01 (*"just above the noise measurement value"* · ≈ 출발 잡음 표준편차의 14 배 [판독 + 카드 산술] · p. 4) — 배위수 · 비-래틀러 (힘 받는 접촉 ≥ 2) · 접촉 길이가 모두 이 판정 위에 선다.  우리 MPM 소성 피복 (근접 띠 0.13 · 0.26 µm 만) 에 '국부 압력 · 소성 변형 증분 > 잡음' 조건을 붙여 다시 세면 씨앗 치우침 (`MPMC-02`) 과 소성 증분을 가를 수 있는지 — 새 런 0 후보 (카드 §10-3).  ⚠ 문턱의 근거가 한 줄 · 독립 검증 · 민감도 없음.  ② **단계 0 규칙 셋을 결과 전에**: 재밍 판정 (정의마다 Z 법칙 계수 2.0 ↔ 4.8) · 접촉 판정 (근접 % · 하중 문턱 · 잡음 기준) · 충전율 정의 (처음 / 현재 부피 · 질량).  ③ **2D 외부 대조 후보 (단계 2–3)**: 재료 (실리콘 E 0.45 MPa · ν 0.495 / 한천 E 10 kPa · ν 0.15 · Ep 1.8 kPa · σy 500 Pa) · 크기 (20 / 30 mm · 높이 15 mm · N ≈ 100 · 작은 : 큰 ≈ 3) · 마찰 ≈ 0 · 일축 0.5 mm 단계 + 1 분 이완이 글로 적혀 있고 저자가 *"benchmark numerical models"* 를 권한다 (p. 13) — 한 속도장 ↔ 입자별 장의 Z · f_NR · L · 형상 · 𝒞 분포를 꼴로 견줄 것 (⚠ 위 자유 = 평면 응력 쪽 · 응력 단위 불확실 · 대표 실험 한 번).  ④ 확보 후보 (litdb 미보유): 같은 저자의 수치 ↔ 실험 비교 PRE 99, 062903 (2019) · 단일 원기둥 지름 압축 Exp. Mech. 59, 453 (2019) (U1 형 · 재료값 출처).

> 2026-11-10 추가 — `bares2021_soft_rigid_mix_experiment_dic_proceedings` 에서 흡수할 것 (11-09 줄의 "확보 후보" 가운데 마지막 **실험 학회판 반입** · 이 계열의 남은 미보유 = ref [12] PRE 99, 062903 (2019) · Exp. Mech. 59, 453 (2019)): ① **피복 · 접촉의 하중 없는 기준선을 결과 전에** — 하중 0 근처 프레임에서 근접만 센 값을 먼저 기록하고 그 뒤 값에서 뺀 것을 함께 보고 (이 실험 출발 13 % · 기하 산술 ≈ 16 %) ② **AM 하중 분담은 접촉력 · 판 반력의 분할로** — SE 변형장에서 추론하지 않는다 (이 글의 "균형" 결론이 그 방식의 실례 · 단단한 입자 응력은 측정 밖) ③ **재밍점 정의를 셋으로 바꿔 Z 법칙 계수의 퍼짐을 기록** — 이 글의 곡선 하나에서도 φj 0.822 (Z = 3) · 0.823 (2022 의 압력 기준 0.92) · 0.84 (본문) · k 2.3–2.6 ↔ 4.1–4.7 [카드 산술] ④ **닫힌 기공 몫** (가장자리에 안 닿은 빈틈) 을 열린 기공과 따로 — 이 글의 빈틈 넓이는 상자 전체 빈 넓이 (늘 준다) 와 달리 재밍 뒤 (φ 0.88) 봉우리 (정의 추정).  ⛔ 값 (φj · l · 𝒞 · a · A · std) 전이 금지.

> 2026-11-10 추가 — ★ **입자 간 접촉 MPM (후보 A′) 을 '장 2 개' 로 구현하는 길 + 파괴 뒤 접촉 (R7)** — [Homel17] (`homel2017_mpm_field_gradient_partitioning_fracture_self_contact`).  우리 MPM 이 못 하는 것: SE–SE 미끄럼 · 분리 (한 속도장) · 깨진 조각끼리의 마찰 접촉 (손상장 없음).  흡수할 것: 표면 표지 + 핵 기울기로 노드마다 두 장에 나누는 분할 (Algorithm 1–3) · "한 속도장 ↔ 미리 나눈 다중 장 ↔ 분할" 세 해를 같은 문제에 겹치는 검증 설계 (단계 3) · 계 전체 에너지 수지 + 수치 소산 띠 (탄성 기준 2.5 %) 로 알고리즘의 가짜 소산을 재는 틀.  그 논문이 **주지 않는 것**: 소성 · 준정적 압밀 · 탈압 · 3D 정량 검증 · 3D 비용 · 접촉의 해석해 시험 · 셋 이상이 만나는 노드의 오차 · 지름당 셀 수 규칙 · 띠 두께 / 표면 탐지 문턱의 값.  선행 점검 (GPU 불요 · 카드 추론): 위 [Bardenhagen00/01] 줄의 "노드당 물체 수 (≥ 3 비율)" 통계가 그대로 이 방법 (두 장) 의 근사가 걸리는 자리의 크기다.

> 2026-11-11 추가 — ★ **변형과 함께 푸는 장 (확산) + 자유 변형률 · 명시적 MPM 의 질량 스케일링 선례** — [Gritton17] (`gritton2017_mpm_chemomechanical_coupling_silicon_anode` · 규소 음극 나노기둥 · 값 전이 금지).  우리 MPM 이 못 하는 것: 변형 중에 수송 장을 같이 푸는 것 (STEP3 는 굳은 구조의 사후 풀이) · AM 부피 변화 (자유 변형률) 를 구성식에 넣는 것 · 판 · 벽 · AM 자리의 미끄럼 · 분리 (그 논문도 못 한다 — 붙음).  흡수할 것: 확산 5 단계 (식 4–8) 와 1D 해석해 시험 · d = d^e + d^p + d^c 꼴 (우리 곱셈 꼴로 옮길 때 계수는 로그 변형률 기준) · 밀도 (재하율) 가 크게 다른 두 계산을 같은 시각에 반쪽씩 겹치는 준정적 점검 그림 · "붙은 계면으로는 미끄럼 ↔ 상대 물체 변형을 가를 수 없다" 는 저자 문장.  그 논문이 **주지 않는 것**: 압밀 · 기공 · 다입자 접촉 · 응력 결과 · 3D 격자 · 입자 수 · 쓴 밀도 · 실험 정량 대조 · 역학의 수치 검증 → 우리 판 Mach 규칙 · 판 반력 판독의 근거로 쓰지 않는다 (선례로만).

> 2026-11-11 추가 — ★ **기공 연산자를 결과 전에 적는 일 · 붙는 접촉으로 조밀 끝까지 누를 때의 점검** — [Bardenhagen05] (`bardenhagen2005_mpm_foam_densification_simulation` · 탄성 발포체 단위 셀 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 물질점으로 추적한 고체 부피 (식 1 꼴) 를 같이 내는 것 (지금은 고체 부피 고정 = 식 2 꼴뿐) · 판 반력과 바닥 반력의 차 (관성) 를 준정적 지표로 적는 것 · 조밀 충전 압축에서 기공의 격자 수렴 (U6).  흡수할 것: ① 두 꼴의 기공을 시점 (누른 채 / 뺀 뒤) 과 함께 표기 + "추적한 고체 부피 변화 ≈ 평균 압력 ÷ K" 점검 ② 접촉 없는 꽉 찬 블록 ↔ 해석해 단위 시험 (오차를 변형률 구간별로) ③ 절반 속도 쌍의 판정을 수 (구간 평균 반력의 비 · 차의 rms) 로 ④ 반력 곡선을 매끈하게 할 때 창 · 차수 · 맞춘 런을 산출물에.  그 논문이 못 한 것 (소성 · 마찰 · 분리 · 탈압 · 수렴) 은 그대로 우리 숙제다.

> 2026-11-12 추가 — ★ **큰 신장에서의 수치 끊김을 재는 단위 시험 · 감시량 · 오차 노름의 함정** — [Sadeghirad11] (`sadeghirad2011_mpm_cpdi_convected_particle_domain_extension_instability` · 2D · 탄성 검증 재료 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 물질점 국소 신장 (F 주신장) · 최근접 간격 ÷ dx 의 분포를 산출물에 적는 것 · 해석해 (MMS) 대비 수렴 차수를 재는 단위 시험 · Courant 수를 P파 기준으로 적는 것.  흡수할 것: ① 자중 막대 늘어남 시험 (§4.3 조건 그대로 · 해상도 2 · 4 · 8 셀 사다리 · 끊기는 g 와 그때의 국소 신장 기록) ② MMS 두 건 (식 31–38 · 체적력은 기호 계산) 을 **RMS 노름** (÷ √(N_t N_p) — 원문 식 27 의 ÷ (N_t N_p) 를 쓰지 않는다) 으로 + ν 0.49 판 하나 더 ③ 계단 씨앗 (`--se-dump` 복셀 채움) ↔ 경계에 맞춘 배치의 국소 응력 · 피복 차를 한 번 (원문 §4.5 의 교훈).  그 논문이 **주지 않는 것**: 신장 문턱 숫자 · B-spline · MLS 결과 · 소성 · 거의 비압축 · 3D · 계산 시간 — "우리 MLS-MPM 은 어디까지" 의 숫자는 ① 의 우리 시험으로만 정한다 (`gritton2017_mpm_chemomechanical_coupling_silicon_anode` §10 행동 2 의 "1 셀" 경고선도 원전 근거 없음).

> 2026-11-12 추가 — ★ **보간 매끈함 · 셀 넘김 잡음을 우리 MPM 에서 아직 재지 않았다** — [Bardenhagen04] (`bardenhagen2004_mpm_gimp_generalized_interpolation_cell_crossing` · 1D 초탄성 막대 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 해석해가 있는 단위 시험 (준정적 중력 기둥 식 42 · 충격 식 46) 을 우리 코드 (MLS-MPM · 2차 B-spline) 로 돌리는 것 · 입자 응력을 셀 경계와 함께 그려 셀 넘김 잡음의 크기 (W 대비 %) 를 적는 것 · 셀당 물질점 1 · 2 · 4 와 재하 속도 두 단을 격자 사다리와 엇갈려 돌리는 것 · 판 · 바닥 근처 가중 지지가 격자 경계 밖으로 나갈 때의 반력 치우침.  흡수할 것: 오차 노름 식 (47) · 셀 세 자리 × 셀당 입자 셋 설계 · "MPM 은 셀 넘김이 없는 무한소 변형에만" 이라는 저자 권고 · 비탄성 구성식에서 잡음이 이력 변수를 틀리게 키운다는 경고.  그 논문이 **주지 않는 것**: 2D · 3D · 접촉 · 소성 · 탈압 · 큰 변형 (평균 2 %) · CPDI.

> 2026-11-12 추가 — ★ **2D 벤치마크를 3D 회전체로 푸는 길 (축대칭 MPM) 을 아직 고르지 않았다** — [Nairn15] (`nairn2015_mpm_axisymmetric_gimp_cpdi_shape_functions` · 축대칭 GIMP · Neo-Hookean · 금속 시험 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 단계 2 · U1 · U3 를 축대칭 (r–z) 으로 풀 판 · 축대칭 ↔ 3D 같은 해상도 대조 · r 가중 B-spline 전달 · 후프 항 · 축 r = 0 처리.  흡수할 것: 체크리스트 9 항 (질량 라디안당 · 축 노드 r 속도 0 · 자른 축대칭 형상 함수 + T_ip · 면적 기울기 접촉 법선 · 후프 변형률 · 구성식 후프 성분 · 견인 축대칭 꼴 · 내부력 후프 항 · 축 넘김 정지) · 첫 단위 시험 = 균일 반지름 압축 (정확해 식 66–67 · 축 근처 입자 J 균일) · 하중을 입자 힘으로 걸 때의 가장자리 반값 · 면적 드리프트 (Fig. 8).  그 논문이 **주지 않는 것**: 3D 대조 · 계산 비용 · 구 · 누르기 · 떼기 · 탈압 · 접촉 계산 예 · 분말.

> 2026-11-12 추가 — ★ **기저 · 경계 처리가 정하는 수렴 차수를 우리 MPM 에서 아직 재지 않았다** — [Steffen08] (`steffen2008_mpm_implementation_choices_gimp_bspline_boundary` · 1D · 3D 축 정렬 탄성 제조해 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 해석해 (MMS) 대비 수렴 차수 · 판 (`k * dx > wall_z` 노드에 판 속도) · AM 마스크 경계의 기하 오차 진단 (2차 B-spline 최대 3h/2 = 0.21 µm @ n_grid 384 [카드 산술]) · 격자 × 셀당 물질점 엇갈린 사다리 · Courant 를 P파 기준으로 적는 것.  흡수할 것: ① 1D 주기 막대 MMS (식 47–50 · A 0.05 · E 10⁴ · ρ₀ 1 · T = 1/C · Δt 4 × 10⁻⁶ · 8–512 셀 · PPC 2 · 4 · 6) 로 **주기 = 2 차 · 판 방식 Dirichlet = 1 차** (Fig. 10–11) 를 결과 전에 등록하고 우리 코드로 확인 ② 3D 축 정렬 MMS (식 51–53) 에 ν 0.49 판 하나 (거의 비압축에서 차수) ③ 단일 노드 상수 응력 시험 (식 42 · 노드 힘 = 0) 을 국소 불균일 입자 간격으로 (고른 간격은 초수렴) ④ 정지 때 판 아래 물질점 맨 위 z ↔ wall_z 차를 dx 단위로.  그 논문이 **주지 않는 것**: 갱신 순서 (USL · USF) 의 오차 비교 (→ Wallstedt · Guilkey 2008 JCP · Bardenhagen 2002 JCP · 둘 다 카드 없음) · MLS-MPM · APIC · 소성 · 거의 비압축 · 접촉 · 분리 · 탈압 · 2D · 계산 시간.

> 2026-11-12 추가 — ★ **명시 MPM 을 천천히 돌리는 것의 대안 (암시 준정적) 과 그 비용 · 우리 '재하율 효과' 의 물리 몫과 수치 몫을 아직 가르지 않았다** — [Guilkey03] (`guilkey2003_implicit_mpm_newton_quasistatic_fem_comparison` · 2D 가상 초탄성 빌릿 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 관성 없는 기준 해 (정적 FE · 암시 · 해석해) 를 같은 시험에 두는 것 · 판 Mach → 0 극한이 그 기준 해에 붙는지 보는 것 · 운동 에너지 ↔ 변형 에너지 비를 산출물에 적는 것.  흡수할 것: ① U1 · 단계 2 단위 시험 = 이 논문 빌릿 (40 × 40 cm · 4 분의 1 · μ 6.0e6 · κ 6.0e7 dyne/cm² · ρ 10 g/cm³ · 압축성 neo-Hookean · 붙은 강체 판 · 50 % · FE 7.23 cm 정적 / 7.26 cm 동적 50 cm/s) 을 우리 명시 MPM 으로 Mach 2–3 단 (결과 전 기준선: 이 논문 FE 의 정적 ↔ 동적 차 0.4 % · 명시 MPM 오차 9.4 % [카드 산술]) ② 걸음 비 1/(2 · Mach · C) ↔ 걸음당 비용 비로 암시 전환의 손익을 먼저 계산 (우리 42–125 ↔ 이 논문 309 · 3D 강성 행렬 165–760 GB [카드 산술]) ③ 셀당 입자 사다리 (방향당 2 · 3 · 4) 를 국소 큰 변형에서 (이 논문 2 × 2 = 30 % 실패 · 선형 형상 함수 · 암시) ④ 입자마다 장 (후보 A′) 대조에 '접촉 틈 ≤ 2Δx' 를 기공 차 항목으로.  그 논문이 **주지 않는 것**: 소성 (일관 접선 [7] · 이력 변수 자리만) · 거의 비압축 (앞으로의 일) · 암시 반복 안의 접촉 법칙 · 분리 · 탈압 · 3D 계산 · 메모리 · 수렴 허용치.

> 2026-11-12 추가 — ★ **공간 · 시간 오차를 따로 재 균형 Δt 를 구하는 절차를 우리 MPM 에서 아직 돌리지 않았다** — [Steffen10] (`steffen2010_mpm_space_time_error_balance_moving_mesh` · 1D 탄성 주기 막대 제조해 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 한 시각의 공간 오차 (격자 가속도 L2) 와 한 걸음 국소 오차를 따로 재는 단위 시험 · 균형 Δt 를 Courant (P파 기준) 와 견주는 것 · 압밀 침대에서 Courant 계수만 바꾼 팔 (판 Mach · 격자 · PPC 고정) · 격자 사다리에서 PPC 를 함께 바꾼 팔.  흡수할 것: ① 식 (1) · (122) · (126) 의 오차 꼴을 결과 전에 적고 c₁ · c₂ 를 한 점에서 재 균형 Δt 예측 → 다른 해상도에서 기울기 1 → 3 전이로 확인 (그림 14–19) ② moving-mesh 판 = 노드 적분 · 격자 넘김을 끈 진단 모드 ③ '안정 한계 근처면 충분' 은 시험으로 확인 (그 영역이면 Courant 를 반으로 줄여도 답 불변) ④ 보고 칸 = 노름 식 · 평가 시각 · CFL 식 · 반 걸음 초기화 여부 · 예측 허용폭 (이 논문의 인쇄 어긋남 Δt₀ · t · ∫g 가 그 칸이 비어 생겼다).  그 논문이 **주지 않는 것**: 지름당 셀 수 · 접촉 · 소성 · 거의 비압축 · 압밀 · 탈압 · 2D/3D · MLS-MPM · APIC.

> 2026-11-12 추가 — ★ **우리 MPM 은 에너지 장부를 적지 않는다 · 입자마다 속도장 (A′) 의 풀이기 · 저장을 아직 고르지 않았다** — [Cummins02] (`cummins2002_implicit_mpm_granular_newton_krylov` · 2D HMX 근사 · 동역학 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 운동 · 탄성 · 소성 소산 · 판 일의 시계열 (식 85 꼴 장부) · 접촉 없는 이류의 에너지 불변 시험 · 탈압에서 판이 떨어질 수 있는 벽 규칙 · 알갱이 정체성 (SE–SE 미끄럼 · 분리).  흡수할 것: ① 표 II 탄성 알갱이 벽 충돌 (17 × 17 · Δx 8.118 µm · R 50 µm · U₀ −100 m/s · K(λ) 11.36 · µ 7.48 GPa · ρ 1900 · 셀당 4 · 2 µs) 을 우리 명시 MPM 으로 — 결과 전 기준선 = 그림 6 (명시 α 0.25 총에너지 ×14.5 · 암시 처음→끝 +16 % · 첫 접촉 0.24 µs [판독]) ② 우리 Mach 사다리에 장부를 붙여 '관성' 과 수치 몫을 가른다 ③ A′ 를 고르면 알갱이별 노드 목록 + 행렬 없는 NK + 질량 가중 잔차 + WJ 한 층 (여러 층은 이득 없음) · 첫 검사 = 한 노드 세 알갱이 이상 빈도 · 공통 법선 오차 · 접촉 시작 거리 ÷ dx ④ 걸음 규칙은 재료로 다시 (µ·Δε ≤ 0.25 σ_y → 우리 SE 14.6 %).  그 논문이 **주지 않는 것**: 준정적 압밀 · 기공 · 하중 몫 · 탈압 · 3D · CPU 시간 · 해상도 규칙.

> 2026-11-12 추가 — ★ **한 속도장 접촉이 '언제' 시작되는지 (셀 단위 틈) 와 그것이 기공 · 피복 판정에 주는 영향을 우리 MPM 에서 아직 재지 않았다** — [Sulsky94] (`sulsky1994_mpm_particle_method_history_dependent_materials` · 2D · 작은 변형 · 값 전이 금지).  우리 MPM 이 아직 안 하는 것: 이 논문의 같은 탄성 원판 충돌 (E 1000 · ν 0.3 · ρ 1000 · ±(0.1, 0.1) · h 0.05 · s 0.001) 을 우리 코드로 돌리는 것 · 상호작용 시작 틈 / h · 되튐 비 · 총 에너지 변화를 한 속도장과 입자별 장 (후보 A′) 에서 같은 칸에 적는 것 · 탈압 뒤 남는 탄성 에너지를 진동 몫과 잔류 응력 몫으로 가르는 것 · 셀당 물질점 수 수렴 (원문이 *"partial masses"* 를 나누지 않는 대신 권한 시험 · p.185).  흡수할 것: ① 2D 단위 시험 여섯 (균일 병진 정확 · 강체 회전 · 원기둥 기본 모드 — 해석 진동수 x J₀(x) = ((1−2ν)/(1−ν)) J₁(x) [카드 산술] · 탄성 · 탄소성 · 섞인 재료 원판 충돌) ② 결과 전 기준선 [판독]: 탄성 충돌 총 에너지 −4.3 % · 운동량 크기 비 0.93–0.94 · 시작 틈 0.9–1.2 h · 탄소성 −46 % · 0.64 ③ '이력 변수 = 물질점 · 섞인 셀 = 물질점마다 구성식 · 한 속도장 = 자동 no-slip' 의 인용처 (p.179–180 · p.191 · p.195).  그 논문이 **주지 않는 것**: 큰 변형 정식화 · 객관 응력률 · 응력 적분 알고리즘 · 마찰 · 미끄럼 · 압밀 · 탈압 · 3D · 계산 비용 숫자 · 실험 대조.

> 2026-11-12 추가 — `lu2020_insitu_nanoct_calendering_microstructural_evolution` 에서 흡수할 것 (LIB 양극 · 값 전이 금지): ① **영상 대조의 사전 등록 칸** — 분할 문턱 ±10 % → 기공률 0.288–0.353 (0.325 기준 · Fig S12) · 시료 간 ±0.016 (Table S4) · RVE (기공률은 부피 20 % · τ 는 60 % 부터 수렴 [판독] · Fig S14) · 누른 채 / 뺀 뒤 · **옆 구속 유무** (기둥 압축은 두께 감소의 81–84 % 만 기공 감소로 간다 [카드 산술]) · 제 3 상 포함 여부 (단계 0).  ② **지배 인자를 가르는 민감도 두 팔** — 고체 확산 계수를 올리면 용량이 늘고 반응 상수를 올리면 전압만 오른다 (Fig 6G) → STEP4 진단 설계 (흐름 밖).  ③ 압축이 무른 제 3 상을 AM 표면에 눌러 붙여 **반응 면적 −38 · −61 %** [판독 · Fig 3J] — 우리 첨가제가 AM–SE 반응면을 가리는 몫과 같은 자리.  우리가 못 하는 것: 비구형 AM 의 방향 · ovality (구 DEM) · 탄소-바인더의 실제 형상.


> 2026-11-12 추가 — ★ **사이클 ΔV 입력의 창 (x 범위) 을 적는 일 · 탈압 실험의 틀 기준선** — [Koerver18] (`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`).  우리 `--dv-pct 5.1` (`scripts/cycle_contact_ledger.py:604` · help *"Kondrakov 2017 NMC811 3.0–4.3V"*) · `--cycle-dv-sc −0.051` (`scripts/mpm3d_compaction.py:865`) 와 나란히 (판정 없이): 이 논문 ESI NCM-811 **−6 %** (*"when charging to 4.3 V vs. Li"* · de Biasi 2017 인용) · 그림 2a NCM-811 −6.5 % (x ≈ 0.15) · ≈ −3.9 % (x ≈ 0.25) · ≈ −1.4 % (x ≈ 0.46) · NCM-622 −4.8 % (x ≈ 0.19) [판독] — 그리고 **같은 논문의 ASSB 셀이 실제로 간 창은 x 0.85 → ≈ 0.53** (그림 4b) 이라 그 창의 ΔV 는 ≈ −1 % [판독] 다.  흡수할 것: ① ΔV 를 쓸 때 '어느 x 창 · 어느 셀 (액체 파우치 XRD ↔ ASSB)' 을 결과 전에 적는다 ② 고정 변위 틀의 응력 이완은 틀 (PEEK) 몫이 크다 (그림 S5: 셀 65.2 → 62.3 MPa · 빈 틀 65.1 → 62.5 MPa · 15.5 h [판독]) → 탈압 · 유지 실험 대조를 받을 때 '빈 틀 기준선' 칸 ③ 고유변형 해석해 p = 3Kε₀ (식 S6) · 옆 구속 σ₁₁ · σ₂₂ (식 S10 · S11) 을 AM 고유변형 단위 시험 후보로.  ⚠ 그림 2a 의 NCM 자료는 문헌 모음 (refs 35–37) — 원전 확인은 Kondrakov 2017 · de Biasi 2017 카드 (없음 · 정독 n 후보).  탈압 되돌아옴 값은 이 논문에 없다.

> 2026-11-12 추가 — ★ **압밀 · 탈압 결과를 사이클 열화 모형의 출발 상태로 넘기는 일 · 깨진 계면의 반응 처리** — [Taghikhani25] (`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode` · 2D · 선형 탄성 · 값 전이 금지).  우리가 아직 안 하는 것: 충방전 중 응력 · 계면 손상을 푸는 연속체 계산 (우리 접촉 원장은 접촉 단위 뒤처리) · 손상이 반응 · 확산 · 강성을 함께 끄는 결합 (원문 식 21 · 28 · 39 — 모두 (1 − ξ)²) · 과전압의 응력 항 (식 40 · −β_ij σ_ij / F).  흡수할 것: ① 단계 6 산출물 목록에 '성형 뒤 잔류 응력 장 · 계면 상태' 를 적는다 — 이 논문이 무응력 출발로 비워 둔 입력 ② 접촉 원장의 재습윤 세 가지 가운데 이 논문 = forbid (깨진 계면은 다시 살지 않는다 · *"fracture does not lead to activation of new surfaces"*) — 어느 가정을 썼는지 결과마다 표기 ③ 한 방향 적층압은 압력 축과 나란한 계면을 누르지 못한다 (40 MPa 에서도 가로 균열 띠 [판독 Fig. 8b · 14b] · 옆 방향 구속 ≈ ν/(1 − ν)·p) — 적층압 ↔ 재접촉 대응을 정할 때 방향을 나눠 본다 ④ 길이 척도 ℓ₀ 를 고르는 것이 곧 강도를 고르는 것 (σ_c ∝ √(G_c·E / ℓ₀) [카드 산술]) — phase-field 를 들일 때 결과 전에 근거를 적는다.

> 2026-12-21 추가 — ★ **사이클 손상 모델에 SE 소성 · 계면 G_c 를 넣을 때의 짝 맞추기** — [Kong27PF] (`kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` · 2D · 값 전이 금지).  흡수할 것: ① **G_c 는 그것을 낸 E 와 짝으로 옮긴다** — 이 논문은 SE G_c 6.15 J m⁻² (song2025 다공 펠릿 · E 4.7 GPa) 를 E 29 GPa 모델에 넣어 K_Ic 가 0.17 → 0.42 MPa m^½ 로 바뀐다 [카드 산술] → 접촉 원장 · 결합 법칙 입력 표에 'G_c 를 낸 E' 칸 ② **점소성은 '어느 응력에서 몇 s⁻¹' 를 결과 전에 적는다** (n = 20 이면 σ_vm ≈1.7–1.8 σ_y0 에서야 10⁻⁶–10⁻⁵ s⁻¹ · 이 논문은 소성 장을 안 보인다) ③ **phase-field 결과에는 l_c 민감도를 같은 표로** (0.10 → 0.15 µm 에서 방전 균열 −27 % · 용량 +7.1 %p — 격자 수렴은 됐어도 l_c 수렴은 아님) ④ **사이클 결과를 CC · CV 로 나눠 보고** (계면 균열의 57–67 % 가 CV 유지 중) — 우리 `--dv-pct` 사이클 ΔV 입력을 쓸 때 CV 끝 (최대 탈리튬) 상태를 따로 본다.  그들도 못 한 것 = 압력 변수 · 탈압 · 잔류 응력 · 재접촉 · 3D · 검증 실험 · i₀(c) · U(c) 함수 공개.

> 2026-11-12 추가 — ★ **3D 해상 입자 안 확산 · 넘김 연산자 보고 꼴** — [BenHadjAli25] (`benhadjali2025_cgmd_calendering_to_3d_electrochemistry_assb_cathode`). 제조 모의 구조 (CGMD) → 겹침 후처리 → 복셀 다상 메시 → COMSOL 반쪽 셀 방전 (AM 안 **3D Fick** · SE 옴 t⁺ = 1 · AM–SE Butler–Volmer · C/5–C/50) 은 우리 사슬 (DEM → MPM → STEP3 → STEP4) 과 같은 자리 · 우리 STEP4 는 입자별 구형 1D 확산 (표면 유입 균일 살포 · 각도 비해상 = `scripts/step4_dyn.py` 머리 주석의 범위 밖) → 그들 쪽이 앞선 축 · 흡수할 것 셋: ① 넘길 때 상별 부피 보존표 (그들 (1 − ε)·t −26 % 가 반례) ② '쓸 범위' 문지기 (압밀 정도별 수송량이 꺾이면 겹침 인공물 — 그들 35 % 한계의 근거) ③ 손실 분해 두 곡선 (평균 활성화 과전압 · SE 전위 vs 용량 — 그들 그림 6: C/10 · 50 mAh/g 에서 압밀 효과 SE 전위 −81 % ↔ 활성화 −10 % [판독]) · 그들도 못 한 것 = 탈압 · 되튐 · 응력 넘김 · 실험 대조 · 복셀 크기 보고.

> 2026-11-12 추가 — ★ **사이클 중 응력 ↔ 전기화학 양방향 결합 (식 꼴)** — [BenHadjAli26FC] (`benhadjali2026_fully_coupled_chemomech_stress_3d_assb_cathode`). 우리 STEP4 (입자별 구형 확산 + BV) 에는 역학 결합이 없다 · 그들 꼴 = μ = μ₀ + RT ln X − Ωσ_h (식 5) → J = −D(∇c − (c/RT)∇(Ωσ_h)) (식 6) · E_eq = −μ/F (식 9) · ε_int = ⅓ΔcΩI (식 14) · Ω = 3λ/((x − x₀)C_total) (식 15) · 대칭 BV 는 그림 1 에만.  흡수할 것: ① **도입 전 크기 견적** — E_eq 이동 Ωσ_h/F ≈ 3 mV (Ω 3 cm³/mol · 100 MPa [카드 산술]) · 그들 평균 과전압 차 ≈2.3 mV [판독] → STEP4 율속 결론을 바꿀 크기인지 먼저 ② **'완전결합' 인용 범위** — 사이클 중 전기화학 ↔ 탄성이지 가압부터 한 모델이 아니다 ([DEM 우선 (수영)] '가압부터 한 모델' 의 선례 아님) ③ **단위 시험 후보** — 단일 상 모든 면 구속 고유변형 p = 3Kε₀ (`koerver2018_…` 식 S6) 로 사이클 응력 진폭 검산 (그들은 안 했다) ④ **넘김 기록 숫자** — 같은 '20 %' 구조가 이 논문 그림 2a 44.6 µm · 40 × 40 µm ↔ [BenHadjAli25] 표 S1 36.8 µm · 41 × 41 µm (구조 판 · 두께 정의를 숫자로).

> 2026-11-12 추가 — ★ **사이클 응력 계산의 물성 · 경계 · 보고 꼴 (한 방향판)** — [BenHadjAli26OW] (`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`). 흡수할 것: ① **물성 출처 사슬을 표로** — 그들 SE E 18.5 GPa · ν 0.3 은 Li₂S–P₂S₅ 유리 원전 (SI 표 S2) · 우리가 사이클 응력을 계산하면 LPSCl 실재값 (DFT E_VRH 22.06 · ν 0.360) 을 쓰고 성형 연화 E (1.35 · 1.53) 와 섞지 않는다 ② **두 압력 차분 = 선형성 진단** — 9 ↔ 68 MPa 의 두께 차가 C/5 · C/10 · C/20 에서 0.86 · 0.87 · 0.71 %p (거의 사건 무관) → 우리 단계 6 (탈압) 에서 두 끝 압력의 차분 강성이 이력과 무관한지 본다 ③ **% 와 기준 길이를 같이** — 같은 두께 변화가 0.98 / 0.78 % · 2.52 / ≈2.25 % 로 인쇄된 반례 (µm ÷ % = 43.9–54.9 µm ↔ 표 S1 36.8 µm) ④ 그림 · 색 막대 포화 (0–2 GPa · ±50 MPa) 대신 응력 분포 백분위 · 부피 분율로 보고.  그들도 못 한 것 = 탈압 · 압연 응력 넘김 · 소성 · 접촉 분리 · 실험 대조 · 메시 수렴 · 면적 · τ 계산법 보고.

> 2026-11-12 추가 — `meyer2017_calendering_compaction_resistance_line_load_exponential_model` 에서 흡수할 것 (액체 LIB 압연 · 값 전이 금지): ① **압밀 곡선 요약 식의 사전 등록** — Heckel 직선 (한계 = 진밀도 · 2 수) 인가 한계를 푼 지수 포화 (3 수) 인가 · 맞춤 범위 · 가중 · 점 수 · 자유도 병기 (끝점이 범위에 따라 1.74 → 1.80 g/cm³ 로 옮긴 실례) ② **누른 채 ↔ 뺀 뒤 표지** — 같은 식의 γ 가 상태에 따라 한 자릿수 다르다 (`heck2026_densification_sulfide_se_binder_scalable` 0.32–0.45 GPa ↔ 26–61 MPa) ③ **기공률 연산자 · 분모 밀도 · 측정 창을 값 옆에** (기하 ↔ 수은 5–10 %p) ④ 압연 문헌의 N/mm 는 접촉 길이 가정 없이 MPa 로 옮기지 않는다.  우리가 아직 안 한 것: 순수 SE · 복합 다압력 곡선을 '시작점 · 끝점 · γ' 로 줄여 압력 축 황화물 자료와 견주는 일 (결과 전 등록 뒤).

> 2026-11-12 추가 — ★ **단위 시험 U1 (한 알 압축) ↔ U5 (입자끼리) 를 잇는 검사 · 강성 보고 규약** — [Paulick15b] (`paulick2015_particle_contact_stiffness_two_particle_method` · 유리 구슬 실험 · 값 전이 금지).  우리가 아직 안 하는 것: 접촉 하나의 힘–변위를 실험과 견주는 단위 시험 · 강성을 접선 / 할선 · 가압 회차와 함께 적는 일.  흡수할 것: ① **두 배치 뺄셈** — 한 알 (벽–입자–벽) 과 두 알 (벽–입자–입자–벽) 을 같은 판으로 눌러 같은 힘에서 변위를 빼면 판 · 장치 몫이 지워진다 (식 6–8 · 실제 연산은 컴플라이언스 차 — 식 8 은 강성 차로 인쇄).  계산에서는 판이 강체 · 무마찰이면 대칭으로 **δ(두 알) = 2·δ(한 알)** (같은 힘 · 첫 가압 · 재료 법칙 무관) [카드 산술] → 해석해 없는 소성 입자에도 쓰는 U1 ↔ U5 일관성 검사 ② 강성 값에는 정의 (접선 · 할선 — Hertz 에서 1.5 배) · 회차 (첫 가압 ↔ 재가압 1.26 배) · 정규화 (R\* · E\* 의 인수 2 규약) 를 붙인다 ③ 접촉 항복압 절차 (F ↔ δ^1.5 에서 Hertz 직선을 떠나는 점 → p = 1.5·F/(π R\* δ) · 식 9) 와 함정 셋 (R\* · 판 접촉의 선행 항복 · 원점 근처 맞춤 곡선).  ⚠ 변위 측정 사양 · 장치 컴플라이언스 · 빈 판 시험이 원문에 없고 두 입자 곡선에 오차 막대가 없다 (뺄셈이 산포를 2.8–3.6 배 키움 [카드 산술]) → 이 자료를 코드 검증 값으로 쓰지 않는다.  우리 규모 (µm · µN) 의 같은 측정은 원문 ref 35 · 36 (서브마이크론 단일 입자 압축 장치) 쪽 — 카드 없음.

> 2026-11-12 추가 — ★ **출발 충전율 · 재밍 충전율을 결과 전에 적는 칸** — [Onoda90] (`onoda1990_random_loose_packing_uniform_spheres_dilatancy_onset` · 유리 구 실험 · 값 전이 금지).  우리가 아직 안 한 것: DEM 침강 뒤 (판이 닿기 전) 충전율 φ0 의 기록 · '판 응력이 처음 오르는 충전율' φJ 의 문턱 의존 보고 · 순수 SE 가루의 부은 · 탭 밀도 실측.  흡수할 것: ① 단분산 무점착 구 붓기의 φ0 대조 띠 0.555 (구속 → 0) – 0.635 ± 0.005 (RCP) ② φJ 는 응력 문턱 → 0 외삽 값을 함께 (이 논문이 유효 중력 → 0 으로 외삽한 것과 같은 꼴) ③ 출발이 0.555 인지 0.635 인지에 따라 기공 10–13 % 까지의 판 이동이 36–38 % ↔ 27–29 % [카드 산술] → σ_y 를 맞출 때 출발 충전을 고정 · 기록 ④ 벽 효과: 상자 폭 / 입자 지름 10 → 평균 충전율 약 1 % 낮음 · 200 → 무시 (작은 판정 상자는 안쪽 영역 값 병기) ⑤ 붙는 접촉 (한 속도장) 은 이 하한 아래에서도 하중을 지는 구조가 설 수 있다 (원문의 결합 입자 문장 · 정성 · 카드 추론) ⑥ MPM J2 에는 전단 팽창 항이 없다 — 0.555 위의 충전이 전단될 때 부푸는 것은 미끄럼 · 분리가 있는 DEM 쪽 몫.

> 2026-11-12 추가 — `song2025_insitu_ct_dem_cathode_calendering_nominal_stress_breakage` [Song25CT] 에서 흡수할 것 (액체 LIB 양극 · SE 없음 · 값 전이 금지): ① **R7 보고 칸 하나** — AM 입자마다 max(접촉력)/d² (= 이 논문의 σm) 를 접촉 덤프에서 세어 67 MPa (원뿔 팁 실측 [Wheat23]) · 200 MPa (이 논문 · 인용 한 점) · 207 MPa (평판 실측) 을 넘는 **수 분율과 부피 분율** 을 Auerbach 등급 옆에 싣는다 (후처리 · 이 논문은 수 분율만 내 작은 저하중 입자가 많으면 분모가 는다: 넓은 분포에서 0–50 MPa 구간 몫 0.6 → 17.5 % [판독]) ② **기공률 유효성 표지** — 케이스마다 ε_union − ε_sphere 를 싣고 (이 논문 DEM 은 압축비 50 % 에서 15.2 %p), 영상과 견줄 때는 고체 기둥 (1 − ε)·t 의 보존을 먼저 본다 ③ **영상 → DEM 넘김의 절차 예** — 입자 분리 → 등가 구 일대일 (942 개 · 100 × 100 × 87.5 µm · 옆 주기) → 틈 ≤ 0.3 × 반지름 합이면 결합 — [Zhang26XCT] 의 '(장기) X-CT 기반 독립 초기구조' 에 붙일 자기 시료 판 ④ **문헌 귀속 정정** — 우리 문서에서 '2 GPa (Song 2025)' 라 쓰지 않는다 ([He26Cal] 의 귀속은 그 원문 재확인 뒤) · E_NCM 47 GPa 의 출처는 Lundkvist 2024 로 적혀 있다 (원문 미확인 · 논문 에이전트 후보).  ⚠ 한계: 맞춘 값이 무엇인지 미기재 · 인쇄된 입력 (E 47 GPa · Hertz) 으로는 DEM 의 응력 수준이 약 한 자릿수 재현되지 않는다 [카드 산술] · 탈압 없음.

> 2026-11-12 추가 — `meyer2018_calendering_process_model_active_material_mass_loading` 에서 흡수할 것 (액체 LIB 압연 · 값 전이 금지): ① **끝값을 맞춤에서 빼는 꼴의 사전 등록** — ε = ε_0·(p + (1 − p)·e^(−q/γ)): 끝값 비 p 를 무엇으로 정했는지 (이 논문 = 경험값 0.4 · 충전 이론의 0.54 아님) · 닿은 값인지 점근값인지 (0.447 ↔ 0.4) · 적용 범위 (구형 · 첨가제 ≤ 10 wt%) 를 값 옆에 ② **혼합물 고체 밀도의 평균 식** (ρ = (Σ w_i/ρ_i)⁻¹) 과 성분 밀도를 기공률 값 옆에 — 평균 방식 하나로 같은 전극이 5–9 %p (0.57 → 0.52 · 0.26 → 0.18) ③ **한 지수 맞춤은 R² 대신 오차 대비 잔차 (reduced χ²) 와 구간별 부호** — 끝점을 지나도 초기 구간에서 0.02–0.04 어긋난다 ④ 선하중 기준 저항은 부하에 비례 → **두께 (침대 높이) 가 다른 압밀 저항을 견줄 때 정규화 기준을 적는다** (우리 압력 축 P_y 가 침대 두께 · 벽 마찰에 무관한지도 한 번 확인) ⑤ **조건 R7 칸**: 입자 하나의 파괴 세기 정의 (첫 파괴 힘 ÷ 투영 면적 πd²/4 ↔ `song2025_insitu_ct_dem_cathode_calendering_nominal_stress_breakage` 의 f/d² 는 π/4 배) 를 맞춘 뒤 견준다 — 이 논문 NCM811 중앙 ≈63 · NCM622 ≈139 · NCM111 ≈274 MPa [판독] · '약한 입자 = 잘 눌리는 전극' 이 아니다.  우리가 아직 안 한 것: 얇은 침대 (입자 ≈3–6 층) 의 벽 · 표면 효과를 실험 자료 (이 논문: 3 층에서 압연 전 기공률 +0.12 · ≈6 층부터 일정) 와 나란히 보는 일.  ⛔ `kollenda2024_time_sensitivity_calendered_electrode_springback_storage` 가 이 논문을 근거로 든 '두께 ↔ 재배열 · 소성 변형 → 덜 되돌아옴' 은 원문에 없다 (탈압 근거로 쓰지 않는다).

> 2026-11-12 추가 — `cottrino2013_insitu_xct_granulated_alumina_die_compaction` [Cottrino13] 에서 흡수할 것 (알루미나 과립 · 값 전이 금지 · 방법만): ① **기공률 연산자 등록 칸 하나 더 — '세는 기공의 최소 크기'**: 영상 · 복셀 기공률은 문턱보다 큰 기공의 분율이다 (이 논문 '2 µm 초과' = 사실상 검출된 것 전부 · 복셀 하나의 등가 지름 3.1 µm [카드 산술]) → 우리 MPM 복셀 · STEP3 pore 지표를 실험 (기하 밀도 · 영상) 옆에 놓을 때 문턱을 같이 적는다 ② **기둥 보존 검사를 영상에도** — (1 − ε)·H 가 일정한지 먼저 본다 (이 논문 +4 … +20 % → −8 … −12 % [카드 산술]) ③ **불균일의 최소 보고 꼴** — 높이 여섯 구간 값 + 위 − 아래 차 (이 논문 최대 11.4 %p @ 13 MPa → 27–28 MPa 부터 대체로 1 %p 안 [판독]) · 실제 금형 펠릿 (벽 마찰 · 높이/지름 0.4 에서 전진 펀치 쪽 모서리 치밀 · 아치꼴 저밀도 영역) 과 우리 옆 주기 RVE 를 견줄 때 이 차를 먼저 적는다 ④ **결함 관측량 정의** — 크기 등급별 수 밀도 (50 µm 초과 · 20–50 µm) · 가장 큰 열 개의 평균 지름 · 개수 분포는 이어진 큰 기공 하나를 0 으로 센다는 함정 (부피 가중을 함께) ⑤ **밀도 지도는 회색값 보정 + 빔 경화 점검 뒤에만** (저자 스스로 시료 · 압력 사이 비교 불가라 적음 · R.H. 90 시료의 '벽 쪽 치밀' 은 빔 경화와 분리되지 않았다 [카드 비판]) ⑥ **출발 상태를 결과 전에 고정 · 기록** (느슨 32.5 → 다짐 34.5 % · 손 다짐 · 위 · 아래 크기 편석 — 이 논문은 Fig 9 와 Fig 10 의 '처음 상태' 가 서로 다르다 [판독]).  우리가 아직 못 하는 것: 응집체 (2 차 입자) 가 깨지는 단계 — DEM 구는 깨지지 않고 MPM 은 SE 를 한 덩어리로 둔다 · 금형 벽 마찰 (계수 자료는 이 논문에도 없다) · 꺼낼 때의 거동 (이 논문도 측정 없음 — *"due to die friction effects during ejection step, the green parts will be destroyed"* 는 예상).  ⚠ 한계: 압밀 곡선 · 힘–변위 · 보정 밀도 · 반복 없음 → DEM 검증 표적으로 읽을 수 있는 것은 높이 (압력) · 보이는 기공 · 결함 통계 [전부 판독] 뿐.

> 2026-11-12 추가 — `dixit2022_isostatic_pressing_ssb_large_scale_manufacturing_review` 에서 흡수할 것 (등방 가압 리뷰 · 다른 재료 · 값 전이 금지): ① **가압 방식 표지** — 우리 계산 결과마다 "상온 · 단축 · 300 MPa · RVE (DEM 가로 주기 · 금형 벽 마찰 없음)" 을 적는다 (원문 분류로는 황화물의 표준 실험실 조건 · 양산 후보 WIP ≈490 MPa · 70–135 °C · 5–10 min 과는 압력 · 온도 · 시간이 다 다르다) ② **단축 ↔ 등방 대조를 등록할 때의 칸 넷** — 압력 · 온도 · 유지 시간 · 순차 여부 (그린 펠릿 위 덧누름) · 등방 팔의 결과 전 대조 항목은 이 리뷰가 아니라 `interfacial_impedance_formulation_assb_cathode` (Choi 2024 · 세 방식 × 300 · 400 · 500 MPa · 원 논문 Fig 4 재판독 뒤) 와 `martinbouvard2003_dem_composite_cold_compaction` (등방 ↔ 금형 DEM · 구속 계수 · 횡 ÷ 축 응력비) 에서 ③ **등방 팔 = 아직 못 하는 것** (`benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` 줄 ① 과 같은 빈칸): 세 축 응력 제어 경계가 필요 · [카드 산술 · 탄성 일축 변형의 측압 계수 K₀ = ν/(1 − ν)] MPM 의 SE (ν 0.49) 는 K₀ 0.96 → 300 MPa 일축 변형에서 평균 응력 292 MPa 로 이미 거의 정수압 · DEM 접촉 입력 (ν 0.30) 꼴이면 186 MPa → 조밀해진 MPM 연속체에서는 등방 전환 효과가 작게 나올 것이고 입자 침대의 측압 계수는 탄성 식을 따르지 않는다 — 풀기 전에는 크기를 말하지 않는다 ④ **온간 · 유지 효과 = 우리 모델 밖** (온도 인자 0 · 속도 무관 — 같은 카드 줄 ② 와 같다) — 18 배 연화 값을 WIP 조건으로 옮겨 쓸 근거가 이 논문에 없다 (LPSCl 값 0 건) ⑤ **기공 연산자** — 단층 분할 기공률 (0.15 %) ≠ 질량 · 치수 기공률 (0.15 % 를 '상대 밀도 99.85 %' 로 옮기지 않는다) ⑥ **탈압**: 원문은 *"a hold and a relaxation process to ambient conditions"* · '천천히 감압' 뿐 — 조건 R4 에 줄 값 없음 · CIP 단층 단면의 긴 틈 [판독] 은 원인 미상 ⑦ (흡수하지 않을 것) 기술경제 ~$1–20K/GWh — SI 스프레드시트 수식의 전극 면적이 팩 Ah 기준이라 1/240 · 셀 적층 CIP 열이 1/10 [카드 산술] → 그대로 인용하지 않는다.

> 2026-11-12 추가 — `hayashi2025_wip_temperature_void_xct_wet_process_ncm111_lpscl_cathode` [Hayashi25] 에서 흡수할 것 (등방 600 MPa · 바인더 시트 · 값 전이 금지): ① **기공 연산자 등록 칸 둘 더** — 영상 갈래에 **탄소 (· 바인더) 가 섞였는지** (이 논문 = 기공 + 탄소 · 바닥 0.04 ≈ 탄소 + 바인더의 부피 몫 0.05 [카드 산술]) 와 **기둥 보존 검사를 했는지** → 우리 복셀 지표를 CT 값 옆에 놓으려면 탄소 상을 기공과 합친 갈래로 다시 세야 한다 ② **우리 3D 결과에 거는 자체 검사** — 가압 전후 AM 기둥 (φ_AM × 두께) 보존 · 남은 기공이 어느 상 옆에 있는지 (이 논문 Fig. 2 꼴의 세 갈래 그림) ③ **없는 축의 한정어** — 유지 시간 · 온도 (1 s → 60 s · 상온 → 150 °C 에서 보이는 기공 −5.9 · −1.8 %p) 는 우리 모델 밖 ④ **경계 조건** — 봉지 속 유체 압력인데도 변형은 두께 방향뿐 (AM 기둥 보존) → 시트 + 등방압 ≈ 일축 변형 + 균일 수직 압력 [카드 해석] ⑤ 실험 원측정을 받을 때 두께 + **질량 · 면적 · 진밀도 · 압력 상태** 를 같이 (이 논문은 없어서 전체 기공을 못 닫는다).  EIS 호 폭 ≈123 → 75 → 64 Ω [판독] · 봉우리 주파수 불변 = 닿은 면적이 는 꼴 [카드 해석] — B 절 Rint ② 문헌의 정성 짝 (맞춤값 미인쇄 · 호의 귀속은 인용 하나).

> 2026-11-12 추가 — `kawaguchi2018_dry_coating_model_se_particle_powtec` 에서 흡수할 것 (모델 물질 · 값 전이 금지): ① **출발 배치 표지** — 복합 압밀 결과마다 "AM 배치 = 무작위 삽입 (단순 혼합 상당)" 을 적는다 (같은 재료 · 압력에서 혼합 상태만으로 공극 0.20 → 0.12 · AM–AM 단면 접촉 수 3.2 → 0.57 [판독 · 카드 산술]) ② **코팅 형성은 우리 모델 밖** — 게스트 소성 변형 · 합체로 생기는 ≈0.5 µm 막은 구 DEM (강체 구 + 겹침) 이 못 만들고, MPM 에 껍질 출발 상태로 넣으려면 막에 셀 둘 = dx ≈0.25 µm (입자 지름당 ≈22 셀 [카드 산술]) 이 든다 → 코팅 상태는 **입력** ③ **순조성을 공극률 분모에** (30 → 20.24 wt% 가 공극을 0.05 움직인다 [카드 산술]) ④ **압입 대조값의 규모 칸** — "시편 (압분체 / 치밀 덩어리 / 입자) · 하중 · 깊이" 를 적는다 (이 논문 ≈20 N ↔ 나노압입 mN) ⑤ 압입 지수 → 물성 환산식은 방법 출처 [18] T. Futamia, M. Ohira, H. Muto, M. Sakai, Carbon 46 (2008) 671–678 (원문 목록 표기 · 카드 없음) 에 있을 것 — 그 전에는 0.80 · 6.06×10⁻² N^0.5/µm 를 경도 · 항복으로 옮기지 않는다.

> 2026-11-12 추가 — `kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` [Kalnaus23] 에서 흡수할 것 (사이클 중 역학 총설 · 2 차 인용 · Li₆PS₅Cl · 압밀 0 회 · 값 전이 금지 · 문장 · 칸만): ① **우리 모델에 없는 두 축의 한정어 인용처** — "SE 파괴 미포함" ← *"Sulfide electrolytes demonstrate even lower resistance to fracture in the range of 0.2 MPa m1/2 (54)"* (값은 원전 `mcgrogan2017_…` · `song2025_porous_…` 에서) · "점소성 · 시간 의존 미포함" ← 황화물 유리의 상온 압입 크리프 · 이완 문장 (p.5/8 · 크기는 `papakyriakou2021_…` 에서) ② **단계 6 등록 칸 — '압력을 뺀 뒤 언제 쟀나'**: 되돌아옴 = 즉시 몫 + 시간 의존 몫 (Lipon Fig. 4 [판독] 10 s 에 즉시 몫의 0.27–0.30 배 추가) — `kollenda2024_…` 의 측정 유효 기간과 같은 요구 ③ **문헌 역학 값 원장에 '길이 규모 · 변형률 속도 · 온도' 칸 (단계 0)** — 이 총설의 중심 주장 (*"as a function of length scale and strain rate"* · Li 벌크 ≈1 MPa ↔ 76 nm 위스커 244 MPa · Fig. 2 속도 500 배에 응력 2.2 배 (ε 1 %) – 2.9 배 (ε 20 %) [판독]): 나노압입 경도 · 크리프 (깊이 ≈0.2–2 µm — Lipon Fig. 4 ≈0.21 µm · `papakyriakou2021_…` ≈0.2 µm · `mcgrogan2017_…` ≈2 µm · 유지 수 초–수백 초) 를 µm 입자의 300 MPa 압밀로 옮길 때 이 칸이 비면 옮기지 않는다 ④ **모델 재료의 항복 변형률 (또는 E/H) 을 보고 칸으로** — 연화 재료 ≈21 % ↔ 실제 1.4–3.4 % [우리 산술 · C 절 같은 날 줄] ⑤ **접착 · 마찰 값의 지위 문장** — *"Adhesion and friction, two of the key variables directly related to maintaining coherent interfaces, are among the most poorly understood"* · *"quantitative measurements of adhesion remain elusive"* (p.6/8) → 우리 DEM μ · 응집 · 믹서 SE–SE 점착은 '모델 선택값 · 실측 앵커 없음' 이라고 적는다 · 저자의 열린 문제 (vii) *"detailed modeling … that includes length-scale effects, friction, adhesion, and creep"* 는 우리 두 모델 (점착 · 크리프 · 길이 규모 없음) 의 빈칸 목록과 같다 ⑥ (흐름 밖 · A10 사이클 원장) **입력 수준 · 라벨 점검** — `--dv-pct` 5.1 (help 글 = Kondrakov 2017 · 격자 수준으로 보임) ↔ 이 총설이 같은 원전으로 적은 "2 차 입자 3.3 % (NMC111) – 7.8 % (NMC811)" · 우리 Auerbach K_IC_AM_P 0.3 / K_IC_AM_S 1.0 ↔ 이 총설 "single-crystal 0.3 · polycrystalline agglomerate 0.1 (55) · 어림 K_C ~ 1" ↔ `xu2017_…` "소결 펠릿 0.309 · 2 차 입자 0.102" — 라벨이 세 곳에서 엇갈린다 (원전 Kondrakov 2017 · de Vasconcelos 2019 = 카드 없음 · 판정 아님) ⑦ **외부 압력의 두 얼굴 (A10 §5 스택압 ↔ 재습윤 미결)**: *"The current practice is to negate the effects of cracking in composite cathodes by applying external pressure to the cell. This, however, creates a complex stress state inside the cathode with the possibility of local regions with high shear, which can induce further cracking (75)."* (p.5/8 · 값 없음 · 원전 Yamamoto 2020 = 카드 없음).

> 2026-11-12 추가 — `dang2019_nmc111_secondary_particle_flat_punch_fracture_strength` [Dang19] 에서 흡수할 것 (NMC111 · 고립 입자 두 점 하중 · 값 전이 금지): ① **R7 판정 기준에 규약 열** — 같은 입자 강도가 2.8F/(πd²) (이 논문 · `stallard2022_…`) · F/d² (`wheatcroft2023_…` · `song2025_insitu_ct_dem_…` · 우리 사다리) · F/(πd²/4) (`meyer2018_…`) 에서 188 · 211 · 269 MPa 로 적힌다 [카드 산술] — 결과 전 등록에 규약 · d 정의 (2D 투영 ↔ 구 지름) · Weibull 추정법 (MLE ↔ i/N 회귀 m 4.8 ↔ 5.6) 을 같이 적는다 ② **확률적 파쇄 문턱의 산포** — pristine Weibull m 4.8 (n 33 · 원 자료 SI 표 S2) · Wheatcroft 평판 판독 m ≈4.9 와 같은 자리 — 우리 Auerbach 는 결정론 문턱뿐 ③ **크기 스케일 점검** — 평판 pristine 강도는 입경과 무관 (원 자료 재분석 기울기 −0.16 [−0.40, +0.09]) ↔ Auerbach F/D² ∝ D^−1.  우리가 아직 안 한 것: 압밀 끝 AM_P 의 F/d² 분포를 두 끝 (평판 이 논문 · 원뿔 Wheatcroft) 에 대 분할 분율을 싣는 일 (코퍼스 중앙 접촉 109 MPa = pristine Weibull P_f ≈2.8 % [카드 산술]).  ⚠ 순환 값 (첫 탈리튬화 22 · 첫 리튬화 70 MPa) 은 액체 전해질 + NMP 추출 이력 — ASSB 로 옮기지 않는다.

> 2026-11-12 추가 — `hiramatsu1966_tensile_strength_irregular_piece_sphere_point_load` [HiraOka66] 에서 흡수할 것 (암석 · 탄성 해석 + 광탄성 + 시험 · 값 전이 금지 · 규약 · 해석해만): ① **R7 판정 기준의 규약 칸 원전** — S_t ≑ 0.9 F₀/d² (≡ 1·4 F₀/(2πa²) = 2.8 F₀/(πd²) · 반올림 차 0.98 %) · d = 두 하중점 거리 · 근거 = 탄성 구 중심 응력 + 10 % — 결과 전 등록에 c 를 같이 적고 비교는 하중 공간 (우리 c 1 분류기 = [Wheat23] 와 일관 · c 2.8/π 값은 ×1.122) ② **단위 시험 U1 의 해석 기준** — 탄성 구 지름 압축의 중심 (σθ)₀ = 21/(14 + 10ν) · (σr)₀ = 1 + 10(2ν + 7)/(10ν + 14) · 평균 응력 = 1 (F/(2πa²) 단위 · E 무관 · θ₀ → 0) [카드 산술] → 지름당 셀 수를 바꾸며 중심 값의 수렴을 본다 (하중점 근처는 θ₀ · 해상도 · 급수 항 수에 민감 — 중심에서 견준다) ③ **오래된 해석 그림은 원문 식으로 다시 계산한 뒤 쓴다** — 이 논문 Fig. 5 · '최대 10 %' 는 급수 네 항 절단과 맞고 수렴 해와 다르다 (수렴 해의 경계 점검 = 모자 밑 σr → p) ④ 우리가 아직 못 하는 것: 압밀 끝 AM 의 max(F)/d² 를 진응력으로 옮기는 계수 (두 점 하중 탄성 구 0.79 ↔ 다접촉 · SE 속 = 미지) — 입자별 FE (후보 B) · AM 변형체 MPM (후보 A′) 에서만 닫힌다.

> 2026-11-12 추가 — `stallard2022_nmc811_single_crystal_shear_strength_lithiation` [StallardJES22] 에서 흡수할 것 (단결정 NMC811 · 액체계 무압연 다공 층 · 뺀 뒤 SEM 세기 · Reuss 환산 · 값 전이 금지): ① **AM 강체 · 탄성 가정의 한정어 인용처** — 단결정 NMC811 기저면 슬립 τ_C 86 ± 12 MPa (y = 1) → 39 ± 5 MPa (y = 0.14) (저자 *"upper estimates"* · p.11) · 가장 유리한 방위의 일축 개시 2τ_C ≈ 172 MPa (y = 1) [카드 산술] → DEM (AM E 140 GPa 탄성) · MPM (얼린 AM) 의 AM 에 '소성 · 슬립 미포함' 을 원전으로 단다 ② **R7 의 다른 경로** — 균열이 슬립 뒤에 온다 (*"A negligible proportion of particles crack without slip"* · p.10) · 균열 입자 분율 0.01 → 0.63 (견인력 0 → 946 MPa, y = 1 [판독]) — Auerbach 원뿔 균열과 다른 기전 ③ **경도 → 항복 환산 금지** — H = 3σ_y 는 독립 슬립계 ≥ 5 일 때만 (p.3 · p.11) → `analyze_tabor_regime.py` 의 σ_y,AM = H/3 에 한정어 ④ **문헌 강도 값 원장에 '고체 분율 규약 · 누른 채 / 뺀 뒤' 칸 (단계 0)** — 같은 자료가 f 0.46 ↔ 0 에서 τ_C 86 ↔ 46.5 MPa [카드 산술].  우리가 아직 안 한 것: 300 MPa 끝 AM_S 입자별 Love–Weber 편차 응력 분포를 τ_C 범위 [46.5, 86] MPa 에 대는 일 (결과 전 등록 뒤 · AM_P 다결정에는 쓰지 않는다).  ⚠ 시편에 SE 가 없고 (결합제 7 · 기공 39 vol%) 하중은 Vickers 압흔 아래 박막 견인력이다 — 다이 압밀 · ASSB 로 옮기지 않는다.

> 2026-11-12 추가 — `ai2011_rolling_resistance_contact_models_dem` [Ai11] 에서 흡수할 것 (2D 원판 · 고무 같은 광탄성 재료 · 중력 · 값 전이 금지 · 시험 꼴 · 규칙만): ① **우리 cdt 의 정지 거동 단위 시험 (U2)** — 정본 카드들 (`shenouda2020_dem_metal_powder_am_liggghts_tutorial` L233 · `otani2025_dem_se_dispersion_aggregation_compression` L367 · `nase2001_granular_bond_collision_number_wet_cohesion` L158) 이 적은 대로 우리 압축 · 믹서 덱 구름마찰은 `rolling_friction cdt` = 이 논문 A 부류의 꼴 [카드 대조 · 리포 미대조] → 10° 경사 원판 (μ_r 0.2 · β 11.3° > α) 이 C 는 작은 되굴림 뒤 정지 · 정지 토크 m g R sin α = 4.71 × 10⁻⁶ N·m [카드 산술] · A 는 평균 각속도 ≈0.05 rad/s 로 기어내림 (p.276) · B 는 되굴러 내려옴 — LIGGGHTS 단일 구로 cdt ↔ epsd2 를 결과 전 등록 (정지 조건 μ_r ≥ tan α) 뒤 잰다 ② **시간 간격 수렴 칸 (단계 0 · 6)** — A 의 정지 토크는 *"a period of twice the time step"* 로 진동하고 잔류 KE 가 Δt 에 걸린다 (25 원판: ~10³ → ~10 정규화 단위 · Δt 5 → 1 × 10⁻⁵ s · p.278) · *"reduced, but not eliminated, by adopting smaller time steps"* (p.280) → 정착 · 판 고정 이완 · 언로딩 판정에 'Δt × ½ 같은 런' 한 번 ③ **μ_r 옮김 규칙** — μ_r = tan β (무차원 · 이 논문) ↔ 편심 e (길이 · 관례) · R_r = r_i r_j/(r_i + r_j) ↔ Jiang 2 r_i r_j/(r_i + r_j) → 정의 · 코드 (cdt ↔ epsd) 를 같이 적지 않은 μ_r 숫자는 옮기지 않는다 (`roessler2019_dem_cohesive_aor_cylinder_lift_calibration` L191 과 같은 결론).  우리가 아직 안 한 것: 우리 μ_r (압축 AM 0.2 / 0.1 · SE–SE 0.1 · 믹서 0.075 — 정본 카드 표기 · 리포 미대조) 의 근거 · 보정 기록 · cdt 의 정지 진동이 300 MPa 조밀 침대의 기공 · 이완에 주는 크기 (미측정).  ⚠ 정본 카드끼리 어긋남: `jadidi2023_dem_batch_solid_mixers_review` L101 '우리 덱은 구름마찰을 쓰지 않는다' ↔ 위 카드들의 cdt 표기.

> 2026-11-12 추가 — `du2025_dem_fem_force_chain_collector_damage_calendering` [Du25FC] 에서 흡수할 것 (액체 LIB 양극 · 평판 근사 · 한 방향 FEM · 값 전이 금지 · 정의 · 점검만): ① **힘 사슬 · 하중 분담 출력의 정의 칸** — 강한 사슬 (f > 1 · 분모 = 접촉) 의 수 몫과 하중 몫을 둘 다 · P(f) 분모 · 직물 편차 부호 규약 (⟨n_z²⟩ = 1/3 + F′zz) 을 결과 전에 적는다 (우리 f_AM (a) · (b) 옆) ② **σzz(LW · 접촉 합) ÷ 판 압력 점검** — 우리 DEM 침대마다 (이 논문 0.095 ↔ `zhang2026_xct_…` ≈1.0) ③ **고체 보존 기공 점검** ε = 1 − (1 − ε₀)/(1 − 압하율) 과 기공 연산자 · 상태 칸 ④ **벽 · 판 접촉 매개변수 칸** — 이 논문은 하나도 적지 않았고 그 빈칸이 다른 카드 (he2026 L99 · L100) 에서 '이 논문 출처' 로 채워졌다 ⑤ **한 방향 넘김의 한계 문장** ([DEM 우선 (수영)] 방향 메모) — 'DEM → 연속체 후처리에서는 변형이 돌아오지 않고 박힘의 정의가 둘로 갈린다' 의 문헌 사례 (카드 §7-4 · §8 후보 A).

> 2026-11-12 추가 — `brodu2015_multiple_contact_dem_dense_granular` [Brodu15] 에서 흡수할 것 (하이드로겔 · 탄성 · 값 전이 금지 · 정의 · 설계만): ① **'맞춘 지표 1 · 점검 지표 셋' 표 구조** — 표 I (Rtop 에 γ 맞춤 · errf · errZ · bhat 점검) 를 우리 보정 보고의 기본 꼴로 (무엇을 맞췄고 무엇이 점검인지 결과 전에 · 점검이 같은 자료에서 나오면 그렇다고 적기) ② **측정 해상도 문턱 τ** — 실측 (XCT · SEM) 접촉 수와 견줄 때 계산 쪽 약한 접촉을 같은 해상도로 지운 뒤 Z 비교 (원문 τ ≈ 4 mN · ⟨f⟩ 10 mN) ③ **분포 일치 지표 D = −log⟨B⟩** (Bhattacharyya · 압축 수준 평균 뒤 로그) — 힘 · 겹침 · 크기 분포 비교 ④ **다접촉 항을 넣을 때의 영 점검** (γ = 0 ≡ binary · 비트 같음) 과 **'한 스칼라 ↔ 한 수' 의 식별 한계** (MC-DEM 판 힘 ∝ E → γ 와 E 가 판 힘 하나로 안 나뉨 [카드 산술]) ⑤ **판 힘 ↔ ⟨Z⟩⟨φ⟩⟨b⟩⟨f⟩ 비례 점검** (식 (2) · 기울기 실험 1.12 · MC-DEM 0.99 · 고전 1.04 N per 10⁻³ N m [판독]) — 우리 DEM 침대의 판 압력 ↔ 접촉 합 응력 자기 점검 (위 [Du25FC] ② 와 같은 칸).

> 2026-11-12 추가 — `chandratilleke2010_blade_speed_flow_mixing_cylindrical_mixer` [Chand10] 에서 흡수할 것 (유리 유사 mm 구 · 비점착 · 흐름만 · 값 전이 금지 · 정의 · 보고 꼴만): ① **연화 목적 표지** — 연화 배수마다 '보정 (우리 압축 DEM ÷18 · 기공) ↔ 시간 간격 (이 논문 ÷463 · 우리 믹서)' 을 적고 배수를 서로 옮기지 않는다 (흐르는 침대에서 겹침 ≈ 1 % d 는 인공물 · 바뀌는 것은 겹침 · 충돌 시간 · 접촉 수) ② **접촉 지표의 E · 판정 거리 사다리** — 배위수가 간격 1 ↔ 5 % d 에 ≈ 1 바뀌고 (Fig 4) 저자가 접촉 비 상승을 연화 탓으로 돌린다 (p.5473) → s1 · s2 · 배위수 보고에 E 또는 판정 거리 사다리를 결과 전에 ③ **E 와 dt 를 같이 바꾸지 않기** — 선행 (dt 50 µs · 40 rpm 이하) ↔ 이 논문 (5 µs · 2–100 rpm) 의 '회전수 한 곡선' 비교가 교락 · 실제로 쓴 5 µs 는 연화하지 않은 E 가 요구할 간격과 비슷하다 [카드 산술] ④ **시간 · 회전수 · 에너지 세 축 보고** (같은 결과가 축마다 다른 승자) ⑤ 정본에 없던 이 계열 힘 · 토크 식 한 벌 (Table 1 — 법선 감쇠 부호 · 접선 식의 δ_i 절대값 기호 오식 주의 · 카드 §3-9 ⑥ · §10).

> 2026-11-12 추가 — `stewart2001_dem_pept_bladed_mixer_detailed_comparison` [Stew01] 에서 흡수할 것 (유리 mm 구 · 비점착 · 1 rad/s 저속 유동 · 값 전이 금지 · 방법 · 보고 꼴만): ① **계산을 측정과 같은 연산자로** — DEM 이 속도를 직접 알아도 PEPT 와 같은 사슬 (0.05 s 재표본 · 6 점 속도 · 15 mm 셀 · 셀당 값 ≥ 5) 로 만든 값만 견줬다 (*"only the velocities calculated using the method above have been used"* p.5461) → 우리 기공 · 두께 · 피복을 CT · SEM 과 견줄 때 해상도 · 문턱 · 단면 규칙을 계산 쪽에 같이 적용 (단계 0) ② **영역별 다지표 + 미리 정한 오차 기준** — r² · 기울기 · Δv 세 꼴 (÷ 셀 속력 · ÷ 속력 중앙값 · ÷ 표준오차) · 셀 기준 0.2 · 0.2 · 2.5 (*"not a statistical test, it is a measure of error"* p.5468) · *"a single global criterion could prove to be dangerously misleading"* (p.5469) — 히스토그램은 B–D 를 낫게 보였지만 E 가 더 가까웠다 (p.5466) ③ **경계 마찰을 입자끼리와 따로** — 날 근처 큰 차를 '입자–날 마찰 = 입자–입자 마찰' 가정 탓으로 돌린다 (p.5464) → A′-0 · R2 의 판 · 벽 마찰 칸 ④ **'검증된 연화' 인용 추적** — 2010 · 2012 가 '연화 E 로도 실험과 맞는다' 의 근거로 드는 이 논문은 **E (2.16 × 10⁶ N/m² · Zhou 1999 더미 쌓기 값) 를 고정하고 마찰만** 바꿨다 · 뒤 논문의 마찰 한 벌 = case D (기준 충족 셀 49 % · 다섯 가운데 넷째) → 우리 압밀 DEM ÷18 (기공 보정) 의 근거로 쓰지 않고, 우리 믹서 DEM 의 시간 간격용 연화를 정당화하려면 E 를 바꾼 팔이 필요하다 ⑤ **모의 길이 ↔ 관측 시간 척도** — 25 s 모의로 100 s 재순환을 못 봐 순위 비교로 바꿨다 (p.5462) → 정착 · 이완 · 혼합 판정의 시간 창을 결과 전에 적는다.

> 2026-11-12 추가 — `thorntonyin1991_oblique_impact_elastic_spheres_adhesion` [TY91] 에서 흡수할 것 (탄성 구 두 개 · 재료 이름 없음 · 값 전이 금지 · 시험 꼴 · 법칙 꼴만): ① **U5 표적** — 같은 구 두 개 비스듬한 충돌의 θ 별 남은 선 운동 · 회전 · 소산 · 접촉점 반사각 · 중심 반발각 (그림 6 · 8 · 15 · 17 · `digitized.csv` 248 행) · 접착 없음은 *"independent of impact velocity"* (p.12) → 입자별 속도장 MPM (A′) · DEM 접선 점검을 계산하기 쉬운 속도로 ② **영 점검 (U0)** — γ = 0 이면 JKR = Hertz · 식 (42) = μP → 접착 코드의 γ = 0 판이 접착 없음 결과와 같아야 ③ **D0 접선 점검표** — Mindlin–Deresiewicz 증분 (θ · 되돌림 점) ↔ LIGGGHTS `tangential history` (식 18 + Coulomb) · 반발 계수 감쇠는 저자 결론의 *"no simple rules (e.g., coefficients of restitution, scattering probability)"* (p.13) 쪽 ④ **접착 미끄럼 · 분리 규칙의 꼴 (A′-0 · R2)** — Pc · Tc · μ(P + 2Pc) · 재접착 없음 가정 · stick-slip 조건 P < P*.

> 2026-11-12 추가 — `lyu2026_two_layer_gradient_electrode_calendering_dem_fem` [Lyu26TL] 에서 흡수할 것 (액체 LIB 양극 · 평판 · 항복 없는 구 · 값 전이 금지 · 정의 · 시험 꼴만): ① **넘김 등록 칸 넷** — DEM 구조를 MPM · 복셀 FV · FEM 으로 넘길 때 (a) 누른 채 / 뺀 뒤 (b) 겹침 처리 (겹친 채 · 깎음 · 합침) (c) 무른 상을 형상으로 넘기나 혼합상으로 녹이나 (d) 창 크기 · 위치 · 반복 — 이 논문은 넷 다 미기재 · 창 20 µm = 큰 입자 지름의 1.7 배 (큰 입자 ≈14 개 [카드 산술]) 로 5C 용량을 견줬다 ② **층 연산자 + 층 고체 보존 점검** (층 고체 × 층 두께 ↔ 전체 두께 ±1 %) ③ **두 단계 시험 꼴** — 누름 → 뺌 → 새 층 → 다시 누름 (Fig 6) · 다시 누를 때 첫 압력 (250) 보다 낮은 150 MPa 에서도 이미 눌린 층이 39.4 → 35.2 % [판독] → 우리 언로딩 키트 다음의 '다시 누르기' 점검 꼴 ④ **민감도는 경향만이 아니라 크기도 적는다** — 원문은 *"the qualitative trend of porosity evolution remains unchanged"* 만 적었지만 E_AM 반 → 층 기공 ≈ −3 %p · 결합 강성 0.59 배 → ≈ −1.5 %p [판독 · 카드 산술] ⑤ 함정: 끝 상태 경사 (C2 1.7 %p) 로 5C 차 (98 ↔ 54 mAh g⁻¹) 를 설명하지 않는다 — 입자 배치 몫과 기공 경사 몫을 가르는 계산이 없다.

> 2026-11-13 추가 — `chouchane2019_innov_voxelization_multiphase_meshing` [Chouchane19] 에서 흡수할 것 (메싱 도구 · 액체 LIB · 값 전이 금지 · 절차 · 점검만): ① **넘김 보존 점검 둘의 결과 전 등록** — (가) 입자 → 격자: 상별 표현 부피 ÷ 참 부피 (구 부피 합 / 합집합 명시) + 겹침 처리 (상 우선 · 부피 이동) (나) 격자 → 메시 · 해: 상별 부피 보존 (그들 합격선 < 2 %) + 기공 두 값 + 매끄럽게 전후 — 그들은 (나) 만, 우리 CL-25 원장은 (가) 만 한다 ② **연결성 점검** — 축소 · 해상도 변경 뒤 상별 연결 성분 수 · 관통 (Fig. 3 판독: 면적은 그대로 · CBD 최대 조각 0.077 → 0.049) ③ **3D COMSOL 넘김의 비용 감각** — 7.2 M 화소 → > 48 M 사면체 (≥ 6.8 / 칸 · 177.20 s) · 축소 [4 4 3] → 1.74 M (4.48 s · 32 Gb 책상 컴퓨터) — 우리 STEP3 격자 (dof 수천만 [우리]) 를 그대로 사면체화하면 10⁸ 요소대 [카드 산술] → 축소 · 부분 영역이 불가피하고 그 대가는 ② 로 잰다 ④ **넘김 표지** — 상 코드 메시는 입자 번호를 지운다 (조건 R3 의 반례) · 같은 상 접촉 저항 0 (CF).

> 2026-11-13 추가 — `greenwood1966_constriction_resistance_microcontact_cluster_real_area` [Greenwood66] 에서 흡수할 것 (무차원 금속 전기 접촉 이론 · 값 전이 금지 · 해석 기준 · 규칙만): ① **수송 쪽 해석 기준 넷 (결과 전 등록 · STEP3 · 접촉망 공통)** — 단일 원 R·σ·a = 0·5 (두 몸) / 0·25 (한 몸) · 표 2 76 점 배열 R 0·4226 · 0·2577 · 0·1581 · 0·1238 · 0·1012 · 그림 2 10 점 0·174 · ×2 0·141 · ×½ 0·240 (중심 = 카드 `digitized.csv`) · 맞닿은 육각 7 점 0·1790 (1 차) — STEP3 (CL-81 CF 가지) 에서 기하 협착이 풀리는 격자 규칙을 정한다 ② **접촉망 독립 가정 시험** — 3–7 구 군을 STEP3 로 풀어 독립 Holm + 원기둥 bulk 와 견준다 (최소 발열 원리: 시행 전류로 구한 저항은 상한 — 점검으로) ③ **조각난 접촉면 → Holm 반지름** (식 (8) · 경험 규칙: 바깥 점마다 최근접 간격만큼 밖으로 둘러 등면적 원) — MPM · FE 변형 접촉 · 거칠기 · 막 틈을 수송에 넘길 때 √(ΣA/π) 로 두지 않는다 ④ **저항에서 거꾸로 구한 면적 = 실면적의 상한** (표 2: 실면적 ×625 ↔ 저항 ÷4) ⑤ 선 위 접촉 (섬유 · 줄지은 다리) 은 상호작용이 점 수에 로그로 커진다 (각주 p.1629) — 반지름 하나로 두지 않는다 ⑥ 원문 안 어긋남 (표 1 쌍극 행 1/(ΣI) 0·1793 ↔ 인쇄 0·1743 · 고리 각주 0·425 · 0·496 · 0·567 재현 안 됨 · 그림 7(a) 교차 ≈ 40 ↔ 본문 50 개) 은 기준값에서 뺀다.

> 2026-11-13 추가 — `haervig2017_jkr_adhesion_rolling_reduced_stiffness_dem` [Haervig17] 에서 흡수할 것 (PSL · 무차원 · 단일 충돌 · 값 전이 금지 · 규칙 · 시험 꼴만): ① **'지킨 불변량' 등록 칸** — 강성을 바꾸는 덱 (믹서 SE ref ×20 · ×40 · 압축 ÷18) 마다 떼는 힘 (F₀ · Bo) 을 지켰는지 분리 에너지 (응집수 · 붙는 속도) 를 지켰는지 결과 전에 적는다 (JKR 에서 둘은 (E_mod/E)^{2/5} 만큼 갈림 · 지수는 접촉 꼴마다 다르다 — 단순 JKR 2/5 · SJKR 4/5 [카드 산술] · 선형 hooke/hysteresis [미확인]) ② **U5 단일 충돌 회귀 시험** — 그림 13 꼴: 같은 입자쌍을 E 배수 셋 (1 · 0.1 · 0.01) 으로 충돌시켜 v_final 이 같고 시간축이 X^{2/5} 로 늘어나는지 (PSL–석영 5 m/s 표적 v_final −3.593 · v_max 5.615 m/s · t(v = 0) 0.008855 µs [판독]) — 연화 규칙 · 감쇠 꼴 · 접착 구현을 한 번에 점검 ③ **연화 DEM 의 접착값 = 강성에 묶인 모델 매개변수** 라는 한정어 (식 24 · 검증값 E 271 MPa · γ 0.11 J/m² · e 0.86 은 Krijt 2013 의 맞춤값) — SE–SE 접착값을 표면 에너지 물성으로 인용하지 않는다.

> 2026-11-13 추가 — `wensrich2012_rolling_friction_shape_contact_eccentricity_dem` [WK12] 에서 흡수할 것 (5 mm 구 · 겹친 구 · 중력 안식각 · 값 전이 금지 · 규칙 · 시험 꼴 · 함정만): ① **우리 μ_r 의 지위 기록 (D0)** — 압축 AM 0.2 / 0.1 · SE–SE 0.1 · 믹서 0.075 (정본 카드 표기 · 리포 미대조) 는 원문 말로 '조율 매개변수' (p.410 · p.416) · 모양 근거를 대려면 식 (9) 환산이 R_r 정의 (cdt 의 R_ef = R/2 ↔ 입자 반지름) 와 안식각에서 잰 '절반' 에 따라 SE–SE 0.1 = prolate AR **1.08–1.35** 로 갈린다 [카드 산술] → 두 정의를 결과 전에 적지 않은 환산은 쓰지 않는다 ② **A 꼴 (cdt) 정지 기어감의 3D 증거** — 7000 입자 더미가 모델 A 로는 5 s 뒤에도 정착 중 (p.414 · 수치 없음 · Ai 2011 은 2D) → 언로딩 · 판 고정 이완 판정 전 'cdt ↔ epsd2 같은 침대 한 런' · 'Δt × ½' 를 결과 전 등록 (`ai2011_…` ① ② 와 같은 할 일) ③ **단위 시험 (U2) 기대값** — 단일 구 굴림 (Fig 2): 정지 토크 μ_r R m g · 감속 μ_r g/(1.4R) · 전환 각속도 (5/7)v₀/R · 굴림 진동 2π√(1.4mR²/k_r) 가 판독과 0.7–2 % [카드 산술] ④ **보정 설계 규칙 (단계 0 · 4 · 믹서 D3)** — *"One bulk parameter from one type of test is entirely insufficient"* (p.416) · 같은 칸 두 반복의 차 평균 0.6–1.0° · 최대 2.5° [판독 · 벡터] → 관측량 하나로 맞출 때는 나머지 매개변수를 고정하고 근거를 적으며 반복 런 산포를 판정 띠에 넣는다.  우리가 아직 안 한 것: μ_r 의 모양 근거 (SEM 종횡비 → 식 9) · cdt 기어감의 300 MPa 조밀 침대 크기 (미측정).

> 2026-11-12 추가 — `clemmer2024_bpm_elastic_grain_compaction_beyond_jamming` [Clemmer24] 에서 흡수할 것 — ① **탄성 한정 벤치마크** (U6 변형): 우리 MPM 을 σ_y → ∞ 로 두고 단분산 구 침대를 **등방 주기** 압축해 Fig. 6b 의 P/E_eff(φ_MC) (카드 §3-6 표 [판독]) 와 견준다 — 해상도 사다리 (지름당 셀 수) 와 함께 · ν 0.25 · 0.36 두 점 · 우리 MPM 은 일축 판 압축이 기본이라 등방 주기 모드가 아직 없다 ② **U1 Hertz 대조 꼴**: 구 하나를 매끈한 두 벽 사이에서 눌러 (3/(8R²E_eff)) f = (δ/R)^{3/2} (식 6 · E_eff = 3K(1−2ν)/(2−2ν²)) 와 견줌 — 접촉 문턱 10⁻³ E_eff R² · 겹침 25 % 까지 ③ **단계 0 연산자 이유**: φ_sphere 가 1 을 넘는 크기 (P/E_eff 0.1 에서 Δφ ≈ 0.15 [판독]) 를 근거로 ε_sphere ↔ ε_union 선택 이유를 결과 전에 적는다 ④ **입자 형상 지표**: 볼록 껍질 ε_V · α (식 8 · 9) + z-점수 분포를 MPM 형상 보고 꼴로 ⑤ ⛔ 이 논문은 소성 · 탈압이 없다 — "18 배 연화의 대안" 으로 인용하지 않는다 (탄성 몫 · 형상 · 접촉 상호작용만).

> 2026-11-16 추가 — `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` [KangAGCNF26] 에서 흡수할 것 ([우리 그룹] · 음극 쪽 · 2D 모델 둘 · 값 전이 금지 · 보고 꼴만): ① **측정 안 되는 손잡이의 보고 꼴** — 효과 전달 인자 β 하나를 0–0.005 로 훑어 "용량이 크면 응력이 크다" 가 모든 β > 0 에서 유지됨을 보였다 (SI 그림 S6) — 우리 E_eff 18 배 연화 · MPM σ_y 도 '값 하나 + 범위 + 결론 유지 여부' 로 보고 ② **같은 전류 대조** — 적재를 올리면 전류도 같이 오르는 교란을 0.98 mA cm⁻² 고정 셀로 갈랐다 (SI 그림 S5) — 우리 비교에서 같이 움직이는 둘째 변수를 등록 칸에 ③ **닫힌 꼴 재현 점검** — 표 S3 값만으로 Coble 점도 · 모세관 압력 · SOC 58 % · 호스트 크리프 한계 0.437 mA cm⁻² (σ_stack 20 MPa 대입 ↔ S26 고원 ≈0.44) 가 재현된다 (카드 산술) — 우리 2D 단위 시험도 '표 → 식 → 그림 값' 사슬로 ④ **운전 스택 단계가 우리 계산에 없다** — 이 논문은 20 MPa 위 ΔP 1–2.4 MPa · 파우치 1–2 MPa 운전을 재지만 우리 DEM · MPM 은 300 MPa 압밀 뒤 이완까지다 (언로딩 · 스택 = 진행 중) — 이 숫자는 그때의 흐름 밖 크기 감각으로만.

> 2026-11-16 추가 — `silbert2001_chute_flow_bagnold_spring_dashpot_hertz_dem` [Silbert01] 에서 흡수할 것 (단분산 · 무차원 · 중력 흐름 · 값 전이 금지 · 꼴 · 규칙 · 시험만): ① **D0 덱 인용 규칙** — 압축 덱의 법선 이력 = Luding 2008 계보 (이 논문 아님) · 접선 이력 · Coulomb 절단 · Hertz 배율 = 이 논문 식 (5)–(7) ② **U5 두 입자 충돌 시험** — 식 (10)·(11) 의 ε · t_col 를 우리 덱 매개변수 (E · ν · COR → 강성 · 감쇠) 로 다시 세어 단일 충돌과 견준다 (위 F-P5 'COR ↔ k̂₂ 정합 미감사' 와 같은 할 일) ③ **시간 간격 감사 한 줄** — t_col (가장 단단한 가지) / δt ≥ 50 (원문 p.4) ④ **2D 벤치마크 함정** — 단분산 원판은 정지 때 결정화 → 큰 이력 · A_Bag 도약 · 표면이 아니라 바닥에서 정지 (원문 p.3 · p.6 · p.10–12) → 단계 3 의 2D 침대는 다분산으로 · 결정화 점검을 결과 전에 ⑤ **CN 정의 명시** — 원문 Z_c 정규화 (삼각 격자 = 3 ↔ 3D 정지 '4–6') 가 한 문단 안에서 엇갈린다 → 우리 CN 열에 Z 인지 N_c/N 인지 적는다.

> 2026-11-16 추가 — `xu2023_dem_bonded_particle_fracture_calendering` [Xu23BPM] 에서 흡수할 것 (액체 LIB NMC111 · SE 없음 · 롤 / 평판 · 값 전이 금지 · 꼴 · 규칙 · 함정만): ① **R7 보고 칸 — 위치 · 크기별 손상**: Auerbach 등급 수를 z 세 겹 (집전체 쪽 · 가운데 · 위) 과 입자 크기 계급으로 나눠 싣는다 (이 논문 그림 S8 · S5 의 꼴 · [He26Cal] N2 z-슬랩 응력과 한 표) ② **탈압 보고 꼴**: 압축 → 같은 속도로 처음 자리까지 되돌림 · 최대 압력 기공 ↔ 이완 뒤 기공 · 변위 대비 되돌아옴 (h₂/h₁ · 이 논문 31–38 % [판독]) · 이완 중 손상 몫 (이 논문 3 %) 을 따로 ③ **항등식 검사**: 압축도 · 기공률 · 되돌아옴을 고체 부피 보존 t/t₀ = (1 − ε₀)/(1 − ε) 로 서로 대조하는 줄을 결과 표에 (이 논문 인쇄값은 통과 못 한다 — 40 % 압축이면 16.7 % 여야 할 최대 압력 기공이 26.72 %) ④ **'파괴 기준' 을 입자 하나 + 정성 영상으로 정하지 않는다**: 같은 '10 %' 가 입자 하나 (≈122 MPa) · 전극 전체 (≈144 MPa) 에서 다르다 [판독] — 우리 K_IC (AM_P 0.3) 도 옛 출처가 실재 미확인 (`wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem` §0) ⑤ 실험 두께에 집전체가 들어갔는지 · 압력이 잰 값인지 계산값인지 (이 논문 = 롤 간격 · 두께 공식) 를 기공률 옆에 적는다.  우리가 아직 못 하는 것: 2 차 입자 **안** 결합 끊김 (응집체 AM · 결합 ≈38,470 [판독] · 런당 2–9 일 × 28 코어) — 우리 AM 은 구 하나 (사후 분류만) · 응집체로 바꾸면 결합 반지름 · 강도 · 결합 E 가 새 매개변수가 되고 이 논문도 그것들을 보정하지 못했다.

> 2026-11-16 추가 — `walton1993_chute_flow_hysteretic_normal_3d_tangential_contact_dem` [Walton93] 에서 흡수할 것 (단분산 1 mm · 흐름 · 값 전이 금지 · 꼴 · 규칙 · 시험만): ① **D0 덱 인용 사슬** — 법선 이력 = Walton–Braun 1986 (2D) → Walton 1993 (3D · 이 카드) → Luding 2008 (k₂ 보간 · 점착 = 우리 덱) · 접선 기억 = Walton 1993 식 (1) (γ = 0 → 선형 = TRUBALL) ② **U5 두 입자 충돌** — e = √(K₁/K₂) 가 충돌 속도와 무관 · t_c = (π/2)√(m*/K₁)(1 + e) · α₀ = (1 − e²)α_max [카드 산술] → 우리 덱 k̂₂/k₁ = 1.5 · 3 · 5 의 이력 몫 e 0.82 · 0.58 · 0.45 를 단일 충돌로 확인 (위 F-P5 'COR ↔ k̂₂ 정합 미감사' 와 같은 할 일) ③ **강성 보고 의무** — 연화 결과마다 겹침 분포 (평균 · 최대) + 강성 ×10 민감도 ④ **접선 기억 점검표** — 옛 마찰력 투영 · 크기 보존 · 평행 / 수직 분해 · T* 의 법선력 비례 · 뒤집힘 −T* · μF_N 절단 (원문 p.241 · p.244) = MPM 판 · 벽 이력 마찰 (A′-0) 구현 점검 ⑤ **2D 결정화 경고의 둘째 원문** — '2D 가 3D 보다 훨씬 더 결정화' · 단분산 · 매끈한 벽 · 작은 칸 (p.245) → 단계 3 의 2D 침대는 다분산.

> 2026-11-16 추가 — `chouchane2021_innov_webapp_stochastic_generation_meshing` [Chouchane21] 에서 흡수할 것 (도구 소개 · 액체 LIB 예시 · 값 전이 0 · 절차 · 점검만): ① **넘김 매니페스트 칸** — 구 → 화소 규칙 (상 우선 · 겹침 · 부분 부피) · 해상도 · d / 화소 · 표현 부피 비 · (FE 로 넘기면) Precision · 요소 수 · 수렴 — INNOV 원문은 이 칸들을 적지 않는다 ② **SE 구 범주 없음** — 구 좌표 가져오기 = AM + 반지름 일정 CBD 뿐 (p.1453) → ASSB 덤프 (AM + SE 구) 를 FE 로 넘길 때 복셀화는 우리 규약 (AM 우선 · SE 합집합 · 구 스탬프) 이 먼저 ③ **화소 단위 첨가 상 = 해상도가 형상 척도** (CBD w 규칙) → 우리 첨가제 표현도 해상도 사다리 또는 구 스탬프로 ④ **.tif → TauFactor** = 같은 복셀 구조로 tau2 (수송 tortuosity) 교차 점검 출구 ⑤ 크기 · 시간 감각: 0.64–1.15 M 화소 → 0.19–0.42 M 사면체 · 2–5 s (서버 · 계면 가늘게) [그림 글자 · 영상 관찰].

> 2026-11-16 추가 — `kashkooli2016_nanoxct_lfp_multiscale_rev_tortuosity` [Kashkooli16] 에서 흡수할 것 (액체 LIB · LFP · 압밀 · 역학 없음 · 값 전이 0 · 방법 · 규칙 · 함정만): ① **REV 두 규칙을 결과 전에** — 가장 큰 입자 하나가 들어가는 부피 + 부분 정육면체를 키우며 ε · 비표면적이 띠 안에 드는 크기 (그들의 띠 = ε ±0.04 · a ±4 % · 전기화학 결과로는 REV 를 보지 않음) → 우리 STEP3 · MPM 침대는 σ · tau2 · 피복으로도 같은 sweep ② **방향 평균 규칙 표기** — tau2 방향 평균 = 조화평균 (= f 산술평균) 을 값과 함께 ③ **넘김 매니페스트 칸** (그들의 Fig. 2 · p.502–503) — 건너가는 양 (j_n · C₁s) · 시점 (매 시간 걸음) · 방향 (양방향) · 같다고 둔 양 (계면 φ · c₂) · 서열 결합 (대리 모델) 의 맞춤 오차 · 준정상 가정 비판 (p.497) ④ **물리 범위 점검을 결과 전 항목으로** — 미시 농도 ≤ c_max · OCP 단조 (γ > 0) · 잘린 하한 표시 · 지도 끝값의 내부 일관 (φ₁ − φ₂ 일정) — 이 논문은 c_max 의 4.65 배 · γ < 0 구간을 그대로 그렸다 ⑤ **해상도 함정** — 분해능 ≈ 일차 입자면 영상 고체 = 덩어리 (등가 반지름 0.50 µm [카드 산술]) · 비표면적 3.6 µm⁻¹ 이 같은 논문 구 모형 (반지름 37–72 nm) 의 1/7–1/14 → 맞춘 D · σ 는 그 기하에 묶인다 (우리 STEP3 SE 지름당 2.5–7 복셀 · U1 · U6).
> 2026-11-16 추가 — `ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation` [Ebner13] 에서 흡수할 것 (영상 → DEM 출발 상태 · 단계 5 · 값 전이 0): ① **공개 입자 표의 꼴** — `NMC_<wt>wt_<압연>_objlist.csv` = 번호 · 부피 (복셀 수) · 경계 상자 · 중심 (복셀 지수 [카드 추론]) + 16 bit 표지 영상 · 8 bit 이진 영상 (가운데 889² 화소 = 329 µm) · 16 bit 회색조 2048² (데이터 DOI 10.5905/ethz-iis-1 · 지금 열리는지 [미확인]) — zhang2026 이 0 bar 에서 100 × 100 × 75 µm³ 를 잘라 등가 구 DEM 을 시작한 원전 ② **함정 넷** — 압연 데이터는 다른 시료 (t·φ 점검 먼저) · 탄소 · 바인더는 영상에 없음 (DEM 의 CBD 는 따로) · objlist 부피에 메운 균열이 들어 있을 수 있음 (7 단계 내보내기 → 8 단계 복원 [카드 추론]) · 전극 두께 (입자 중심 범위) 64–126 µm [판독 · S6] ↔ RVE 75 µm 높이 = 위 · 아래 경계층 중 하나만 들어갈 수 있음 ③ **전역 문턱 하나** (16 개 합친 히스토그램에 두 정규분포 · 기대값 평균) = 시료 사이 비교의 공정 규칙 (단계 0) ④ 우리 ASSB 는 SE · AM 대비 · 서브 µm SE (복셀 0.37 µm 에서 지름 1 µm ≈ 2.7 복셀 [카드 산술]) 가 문제 — 이 데이터는 **AM 골격 출발 상태의 꼴** 만 준다.
> 2026-11-16 추가 — `sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` [Sonzogni24] 에서 흡수할 것 (액체 LIB NMC811 · 롤 ≤ 130 MPa · 값 전이 0 · 꼴 · 규칙 · 함정만): ① **C′ 실례의 빈칸 셋을 우리 등록 칸으로** — 맞춘 값 (ζ 둘 + 출처 없는 k · γ 10) · 단일 접촉 시험 (그림 1 의 A → D → 제하 → 당김 끝 = U3 꼴 기대 곡선) · 다접촉 보정 (없음) ② **접촉 매개변수 자기 일관성 점검표** — γ ↔ k_p (식 8–9 → R* 6.4 mm · 1000 배) · k_t/k₂ ↔ Hertz–Mindlin (ν* ≤ 0.25 면 ≥ 0.857 → 0.828 · 0.836 불가) · 항복 식 ↔ 값 (0.461 ↔ 0.40 µm) [카드 산술] — 우리 D0 · C′ 덱에도 같은 세 점검 ③ **공구별 접촉 규칙** — 롤 (마찰 구동 · 점착 0 · 소성 0) ↔ 집전체 (점착 γ 240 · ζ 0.275) = A′-0 사양 칸 (R2) ④ **되돌아옴의 몫 기록** — 저자는 되돌아옴을 롤 접촉 탄성 f_a/k₁ (2.4 %) 로 설명 · 우리 언로딩 키트에 공구 접촉 ↔ 침대 접촉 제하 경로를 따로 (R4) ⑤ **속도 효과 전에 시간 축 점검** — 그림 4 의 롤 통과 742 µs ↔ L_c/v 66 ms (≈ 90 배) · 시간 배율 미기재 ⑥ **오차 막대의 뜻** — 한 런 5 구역의 표준편차 (공간) ≠ 시드 산포 — 우리 보고 표의 칸으로.

> 2026-11-16 추가 — `stershic2015_fabric_tensor_calendering_nmc_xct_dem` [Stershic15] 에서 흡수할 것 (단계 7 · 값 전이 0): ① **접촉 방향 분포 (fabric tensor)** — 접촉 단위 벡터의 N⁽²⁾ · N⁽⁴⁾ (식 2) → F · D (식 3–4 · 3D 계수 15/2 · 315/8 · D⁽ᵏ⁾ = F⁽ᵏ⁾ − δF⁽ᵏ⁻²⁾) → Kanatani χ² (부록 B · 99 %) 로 유의 차수 → Δf⁽ᵃ'ᵇ⁾ 장미도 · 우리 DEM 접촉 덤프 (`pair/gran/local`) 로 상 쌍별 · 압력 단계별 · **누른 채 ↔ 뺀 뒤 (언로딩 키트)** 를 바로 계산할 수 있다 — 지금 우리 쪽에 방향 지표가 없다 ② **판정법 안에서만 견준다** — 같은 90 % · 0 bar 자료에서 복셀 (Fig 3 · 수직 적음) ↔ 타원체 중심 벡터 (Fig 4 · 수직 많음) 가 반대 · 진화 Δf 만 다섯 판정이 일치 ③ 복셀 접촉 방향은 26 방향 양자화 · 워터셰드 수축 · 쌍당 접촉 하나 = CT · SEM 대조의 아래쪽 치우침 ④ 원문의 후속 과제 = 접촉 **크기** 가중 · 기공 · fabric → 손상 텐서 → 연속체 (우리 Holm 면적 가중 · 후보 M0 와 같은 방향) · 2D 계수는 원전 [18] Kanatani 1984 (카드 없음) · ⑤ *"The FT is a critical metric for accurate models of anisotropic phenomena, such as electronic transport through the active particle matrix"* (p.546) — 우리 Kirchhoff 망은 두께 방향 σ 만 푼다 → 같은 CN 에서 접촉이 수평으로 옮겨 가면 두께 방향 σ 가 낮을 수 있다 [카드 추론 · 방향별 수송의 원 연구 = Ebner 2014 (wishlist)].

> 2026-11-16 추가 — `puls2024_interlab_benchmark_assb_cell_reproducibility_21_groups` [Puls24] 에서 흡수할 것 (실험 앵커를 받는 규칙 · 값 전이 0): ① **실험 앵커 등록 칸 = 원문 Table 1** (압력 · 시간 · 압력 이력 · 적층압 · 제어 · In : Li · 로딩 · 초기 OCV · 휴지 시간) + 셀 수 · SD 식 · 실패 셀 수 (원문: 시도 68 · 완주 39 · 실패 43 % — *"The number of non-working cells is generally not reported"*) ② **"n ≥ 2 평균" 표지** — 원문 권고 = 세 벌 평균 + 오차 범위 (특히 적은 함량 첨가제 · 결착제 효과를 논할 때 · p.1316) · 원문의 '두 셀 SD 10.0 → 세 셀 7.0 mAh g⁻¹' 은 모집단 SD · OCV 이상 셀 (A · F) 을 넣은 평균 — 중앙은 4.58 ↔ 4.49 · 이상 셀을 빼면 7.2 ↔ 5.9 · 50 번째 사이클은 4.3 ↔ 5.0 (거꾸로) [카드 산술] ⇒ 차이 주장은 평균의 표준오차 (SD/√n) 로 ③ **건강한 셀 조건** — 초기 OCV ≥ 2.5 V vs Li⁺/Li · 초기 분극 0.10–0.25 V · 적층압 ≥ 25–40 MPa (1–10 MPa = 유지율 저하 · 첫 용량과는 무관) — 우리 셀 예측 (STEP4) 을 실험과 견줄 땐 이 조건을 맞춘 셀끼리 · 실험값 하나를 '정답' 으로 두지 않는다 (같은 재료 · 같은 전기화학 절차라도 0.1 C 첫 방전 21–143 mAh g⁻¹ · 그룹 평균의 중앙 대비 오차 1.4–76.8 % · 조립은 일부러 각자 · 처리 변수 ↔ 성능의 뚜렷한 경향은 원문도 없다고 적는다).

> 2026-11-17 추가 — `tian2017_contact_area_loss_assb_simulation` [Tian17] 에서 흡수할 것 (값 전이 0 · 꼴 · 함정만): ① **'압력 → 실접촉' 법칙은 한 곡선을 인쇄 식으로 재현한 뒤에 쓴다** — 그림 6 곡선은 인쇄 식 26 (E*/σ₀ 1 제곱 · γ = erf(c√σ)) 을 c 비 0.95–0.99 로 따르고, 원문 식 22–23 을 적분한 Persson 꼴 (제곱) 이면 같은 입력에서 20 MPa 실접촉 ≈1.4 % (그림 ≈70 %) · 70 % 에 ≈1150 MPa [카드 산술] → *"20 MPa 70 % → 60 MPa 회복"* 은 이 식 꼴에 묶인 숫자 ② **재가압 회복 배수는 식 꼴에 따라 2.58 ↔ 1.61** (같은 두 C(q) · [카드 산술]) — 우리 탈압 · 재가압 (단계 6 · R4) 의 결과 전 대조에는 방향 (거칠어진 계면 = 같은 압력에서 접촉 ↓ · 더 높은 압력 필요) 만 ③ **기준 함정** — 4.0 V '기울기 0.34 → 0.26' 은 0.1 C 깊은 용량 기준 · 같은 율 기준이면 상대 손실이 접촉 손실의 1.0–1.45 배 ④ Koerver 2018 의 *"re-tightening a cell is not sufficient"* 는 이 원문에 없는 문장 (원문 결론 = 더 높은 압력이면 회복 · 용량 회복은 계산 아님) — 귀속 한정 · 소성 · 박리 · 이력 · 탈압은 원문 밖 (탄성 · 무점착).

> 2026-11-17 추가 — `chung2008_dem_parameters_bulk_behaviour_confined_compression` [Chung08] 에서 흡수할 것 (단계 0 · 4 · D0 · 값 전이 0): ① **출발 상태 감도 팔** — 격자 생성 'switched on' + 낙하 높이 속도 (2.56 m/s = 335 mm) · 생성 간격 1.01 / 1.50 / 2.00 d · 결정 충전 (FCC · Rhombic) 대조 — 단분산 구에서 바닥 몫 0.56–0.85 · K 0.34–0.70 로 갈렸다 (1.01d 는 동원 벽 마찰 0.080 ↔ 1.50d 0.141) [판독] → 우리 단분산 SE 덱 · 정착 단계에 '간격 두 개 + 결정화 검사' 를 결과 전에 ② **정착 판정 = 운동 에너지 < 10⁻⁸ J + 평균 불균형 힘 < 10⁻⁶ N** (한 알 무게 1.3 × 10⁻² N 의 7.7 × 10⁻⁵ [카드 산술]) — 단위 없는 '힘 비' 문턱 ③ **경계 관측량** — 측압비 K = σH/σ̄V (σ̄V = 위 · 아래 판 평균 · 원문 스스로 '근사') · 동원 벽 마찰 μbulk · 링 구간 벽 마찰 분포 · 바닥 몫 ↔ Janssen exp(−4Kμh/D) 자기 점검 (실험 K · μ 로 바닥 몫 49 · 65 % 재현 [카드 산술]) — 우리는 벽이 있는 침대에서도 K 를 내지 않는다 ④ **'sudden unloadings'** (싣는 중 힘 급락 · 마찰 ↑ · 빠른 판 50 vs 1.5 mm/min) = 우리 하중 · 언로딩 곡선에서 속도 인공물로 먼저 의심할 꼴 ⑤ **직접 측정 입력 표 꼴** (값 · CoV · 출처 · '가정' 표시 · Table 1–2).  ⛔ 하중 제거 · 소성 · 기공 · 300 MPa 급 = 없음.

> 2026-11-17 추가 — `berkenkemper2023_compressibility_descriptors_binary_mixtures_deformation` [Berk23] 에서 흡수할 것 (단계 0 · 4 · 5 · 6 · M0 · 값 전이 0): ① **서술자 공간 대조** — DEM · MPM 가압 중 P–ε 곡선을 Heckel Py · Kawakita a · b⁻¹ · ab · Walker W · Johanson K 로 요약해 같은 방식 실험 (in-die) 과 견준다 (Table 1 식 · 회귀 구간: Heckel = 두 곡률 사이 · Walker > 10 MPa · 압축성 = 고원 전) — ab · K 는 조성 축에서 선형이라 혼합 비교에 쉽다 · ⚠ K · W 는 표 1 식 ↔ 그림 값이 어긋난다 (그림의 K = lnSF–lnCP 기울기의 역수 · W = 기울기 자체 [판독 · 카드 산술]) → 우리가 쓸 때 정의를 식으로 적는다 ② **가압 중 ↔ 뺀 뒤 한 표** (ε_in · ER (두께 회복) · E3 (제하 곡선 면적) · ε_out — E3 ↔ ER 상관 0.991 (p.6) = 두 관측량의 자기 점검) ③ **M0 혼합 규칙**: K · W · ab 는 순물질 선형 보간 가능 (끝점 차의 ≤ 0.23 · 무게 · TA_DCP W 제외) · Heckel Py · KL C⁻¹ 은 변형 거동이 다르면 불가 (0.37–0.53) [카드 산술] ④ **음수 가압 중 기공 경고 칸** (진밀도 분모 · 가역 탄성 · 펀치 · 기계 보정 [미확인]).

> 2026-11-22 추가 — `zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane` [Zhang21Mem] 에서 흡수할 것 (값 전이 0): ① **얇은 시편 σ 를 받을 때 같은 재료의 두꺼운 펠릿 값을 함께** — 30 µm 막의 막 저항 0.45 Ω 이 빼는 지그 저항 1.04 Ω 보다 작고 고온 (≥ 55 °C) 막 저항은 0.03–0.14 Ω [판독] 이라 빼기 판정이 값을 정한다 (원문도 1.65 mm 막 재료 펠릿으로 확인 · 그것만이 독립 확인) ② **바인더 섬유의 수송 몫은 부피 꼴 표현으로 0 에 가깝게 나온다** — 접촉망 쪽에서 '목 일부를 막는' 꼴로 담을 자리가 있는지는 우리 쪽 미정 [카드 추론] ③ **분리막 PTFE 는 Li 금속 전위에서 환원** (맨 막 Li 대칭 셀 12 h 안 단락 · 계면 LiF 685 eV · 탄소 D/G 1330 · 1580 cm⁻¹ · '막 안 연속 전자망' 은 μLi 모식 해석) — 우리 'PTFE 불활성' (CL-60) 은 양극 쪽 규약이다 (`han2024_…` 흑연 음극 PTFE 환원과 같은 방향 · 이 논문은 정성).

> 2026-11-22 추가 — `bielefeld2022_li_kinetics_morphology_voids_fem_composite_cathode` [Bielefeld22] 에서 흡수할 것 (전기화학 FEM · 역학 없음 · 값 전이 0): ① **피복 몫만으로는 부족 — 분포 척도를 함께**: 7 µm NCM811 한 입자에서 남은 계면 70 % 를 고정하고 공극 크기 비 d_CAM/d_Void 를 1.2 → 10 으로 바꾸면 0.2 C 공극 과전압 (@100 mAh g⁻¹) 65.9 → 14.4 mV [판독 Fig. 9] (큰 공극 둘 ↔ 작은 공극 160) · 남은 계면 100 → 53 % 에서 0.2 C ≈47 · 40 mV (@50 · @100) [판독 Fig. 8] → 우리 피복 (Hertz · Tabor 띠 몫) 출력에 가장 큰 덮이지 않은 조각 · 조각 수를 결과 전에 함께 ② **PSD 부피 가중 꼬리**: 수 6–7 % 의 큰 입자가 CAM 부피 42–62 % · 표면적 0.173 → 0.113 m² g⁻¹ (−35 %, Table I) [카드 산술 · 인쇄] — 침대 · 실험 PSD 보고에 부피 가중 꼬리 ③ **구조 전극 (원뿔) 의 크기 규칙**: 55 vol% 원뿔 a 2 / 5 / 10 / 20 µm → 활성 계면 0.51 / 0.21 / 0.11 / 0.07 m² g⁻¹ · 1 C 끝 용량 ≈153 / 90 / 32 / 11 mAh g⁻¹ [판독] → *"below 5 μm"* — 우리에게 구조 전극 생성기 없음 (흐름 밖).
> · ⛔ 공극 = 고정 반구 구멍 (압력 · 수축 계산 아님) · ≤ 0.5 C (그림 8 은 ≤ 0.2 C) · 남은 계면 ≥ 53 % (lee2024 2D 모델의 10–100 % · ≤ 5 C 와 범위가 겹치지 않음) · 원문 안 어긋남 (공극 '최대 4 µm' ↔ 비 1.2 = 5.8 µm · '50 mV' 문장 ↔ 그림) · 우리 A10 접촉 원장의 R_ct ∝ 1/A 는 반응 몫만 — 이 논문 공극 과전압엔 확산 몫이 섞인다 [카드 해석].

> 2026-11-22 추가 — `kim2024_r2r_dry_10mah_nca_cathode_ptfe_two_step_calendering` [Kim24R2R] 에서 흡수할 것 (액체 LIB 건식 NCA 막 · 값 전이 0 · 꼴 · 규칙 · 함정만): ① **압력 이력을 상태 변수로** — 2 단 압밀 선도 (1 차 90 / 140 MPa → 2 차 0.8–770 MPa) 는 같은 2 차 압력에서 밀도가 2.9 → 0.8 %p 다르다 → 실험 앵커 · DEM 팔에 '누름 횟수 · 각 최대 압력 · 유지' 칸 (단계 0) ② **재가압 평탄 = 정성 시험** — 누르고 뺀 막은 이전 최대 압력 근처까지 거의 안 치밀해진다 (HM) · 파쇄 · 재배열이 있으면 낮은 압력부터 (IM) → 우리 언로딩 → 재가압 팔이 같은 꼴을 내는지 (단계 6 · R4 · DEM hooke/hysteresis 의 재하중은 제하 기울기를 따른다 [카드 추론]) ③ **분모 칸** — '압밀 밀도 = 전극 밀도 / 세 성분 이론 밀도 합 (4.5 g/cc · 바인더 · 탄소 포함)' ↔ 랩 표준 1.64 (순수 SE) · 복합은 성분별 분모를 같이 적는다 ④ **Heckel 대신 D–log P** — AM 지배 침대는 Heckel 잔차가 활꼴이고 D–log P 가 곧다 (R² 0.97 ↔ 0.997) → M0 서술자는 맞춤 구간 · 꼴을 같이 ⑤ **함정** — 같은 기공률 (같은 3.6 g/cc) 에서도 기공 크기 분포로 R_ion 1.7 배 (CB 0D ↔ 그래핀 2D) · 절마다 기준 전극이 앞 절 최적으로 바뀐다 (그림 사이 같은 값 사슬 — 카드 §3-7) · 유지율 89.5 (p.2) ↔ 82.15 % (p.10).
> · ⛔ 압력 목록 · 다이 · 유지 · 오차 미인쇄 · R2R 속도 · 연속 운전 증거 없음.

> 2026-11-22 추가 — `tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode` [Tao23DM] 에서 흡수할 것 (액체 LIB 건식 PTFE 막 · 값 전이 0 · 꼴 · 규칙 · 함정만): ① **혼합 팔의 관측량을 둘 이상 결과 전에** — 같은 시간 축에서 접착 5 · 8 · 4 N/m · Rct 228.6 · 183.1 · 240.1 Ω · C/2 79.1 · 88.6 · 59.3 mAh/g 는 역 U (30 분 최선) 인데 자립 막 인장은 단조 (10 분 예압 실패 → 60 분 0.43 MPa) ② **혼합 팔은 같은 최종 밀도에서 견준다** — 부하 ≈7.2 mAh/cm² · 두께 ≈153 µm 로 맞춘 설계 ③ **'정도' 단위 = 시간만이면 장비 밖으로 못 옮긴다** — 저자 p.6 *"the optimal DM time depends on the DM techniques and condition which dictate the mixing energy and heat generation"* → 에너지 · 온도 대리값 칸 ④ **윗면 SEM 함정** — 섬유는 단면에만 · 윗면은 캘린더 전단층
> · 우리에게 없는 것 (확인): 혼합 중 PTFE 섬유화 · AM 파쇄 · 발열 — 드럼 믹서 DEM (단단한 구 + SJKR CED) 의 밖 · STEP3 PTFE 중심선 규약 (CL-60) 은 'PTFE–카본블랙 막이 NMC 를 덮음' (60 분) 같은 표면 막을 표현하지 못한다.
> · ⛔ 볼밀 진동수 · 볼 · 분량 · 압연 · 라미네이션 조건 · 기공률 · 반복 시료 · 오차 미인쇄.

> 2026-11-23 추가 — `sun2026_fff_printing_extruded_filament_sph_dry_electrode_preprint` [Sun26FFF] 에서 흡수할 것 (ChemRxiv 원고 · 액체 LIB FFF · 값 전이 0 · 꼴 · 규칙만): ① **DEM 출력 넘김 규약** — 압출 DEM 출구 6 프레임 (990 µm · ≈30,000 입자) 을 *"preserving particle number, phase, radius, and source identity"* (p.9) 로 이어 붙이고 이음매만 국소 이완 · 순환 공급이면 바퀴 번호 표지 → 우리 DEM → MPM 입자 번호 승계 (Ⓑ 연계 · 피복 설계 메모 §4 의 '번호 하나') 와 같은 꼴 ② **부피 규약 둘** — 기준 부피 합 = 공급 · 유량 회계 / 외피 합집합 = 기하 (p.10) ③ **이완 끝 판정** — 최대 θ ≤ 0.01 · rms 속도 ≤ 10⁻⁴ µm µs⁻¹ · 최대 속도 ≤ 10⁻³ · 구간 최대 변위 ≤ 0.1 µm · 결합 집합 대칭차 비 f_E ≤ 10⁻³ 를 연속 3 구간 (500 µs) 만족 (p.17) → 우리 고정 이완 · 언로딩 끝 판정에 접촉 집합 변화율 후보 ④ **σ 와 R 을 같이 보고** — σ_app 순위 ≠ R 순위 (정규화 기하 L/A · p.22 · p.35) ⑤ **요인 설계의 빈 칸** — 수치 중단 2 경우를 *"a numerical limitation, without establishing physical unprintability"* (p.16) 로 표지하고 6 짝 평균임을 밝힌다.
> · ⛔ 실험 · 반복 · 해상도 시험 0 · 필라멘트 원천 런 (방법 절 [36] ↔ 초록 'twin-screw' = [37]) · 접촉 계수 · 경우별 설정 = SI [미확인].

> 2026-11-23 추가 — `zhang2026_mixing_sequence_shear_speed_ptfe_fibrillation_dry_graphite_anode` [Zhang26Mix] 에서 흡수할 것 (액체 LIB 건식 PTFE 흑연 음극 · 값 전이 0 · 꼴 · 규칙 · 함정만): ① **'순서' 팔은 '체류 시간 · 에너지' 와 떼어 둔다** — OSM (함께 투입) 은 PTFE 를 12 분 · TSM 은 2 분 섞는다 · '2000 rpm 은 섬유화를 못 일으킨다' 는 예비 혼합만 한 시료 없이 주장 (p.14) → 순서 효과를 말하려면 같은 체류 · 같은 에너지 대조 팔 (`kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation` 의 'GIDE 에 혼합 에너지 추가' 와 같은 교락) ② **강도에 최적 (역 U)** — 5000 · **10000** · 15000 rpm · 15000 재응집 = 발열 · 표면에너지 **추측** (측정 없음 · 저자 인정 p.14 · p.24) — [Tao23DM] 의 시간 역 U 와 같은 꼴 · rpm 숫자는 기종 밖으로 못 옮긴다 ③ **균일성은 여러 자리 · 정량 지수로** — 믹서 네 자리 표본을 그림 한 장 · 곡선 하나로만 보여 준다 (지수 없음) ④ **표를 그림으로 검산** — 표 S2 행 이름 뒤바뀜 · OSM-10000 분산 = OSM-5000 칸 복사 (그림 판독 ≈0.022) ⑤ **유지율의 기준 사이클** — 파우치 84.9 % = 최대 (≈20 사이클) 기준으로 맞는다 [판독].
> · 우리에게 없는 것 (확인): 혼합 중 PTFE 섬유화 · PTFE–카본블랙 공덩어리 · 발열 · 재응집 — 드럼 믹서 DEM (단단한 구 + SJKR CED) · STEP3 PTFE 중심선 규약 (CL-60) 의 밖.
> · ⛔ 섬유 지름 · 길이 · 섬유화 정량 지표 원문 0 (그림 3k 판독 겉보기 폭 ≈65 nm · 토막 ≥8 µm = 해상도 한계 · CL-66 · CL-67 앵커 불가) · 믹서 기종 · 온도 · 압연 하중 · 기공 · 셀 수 미인쇄.

> 2026-11-25 추가 — `zhou2019_mpfem_2d_copper_powder_die_compaction_release` [Zhou19MPFEM] 에서 흡수할 것 (2D 49 원판 FE 대조 · 값 전이 0): ① **FE 팔은 메시 사다리의 수렴 구간으로만 기준을 삼는다** (그들은 지름당 ≈13 요소 한 메시 — 우리 12 칸 자리) — 결과 전 등록에 '기준 = 사다리 수렴 구간' 을 적는다 ② **압력은 아래판 반력으로** (그들 산정법 미기재 — 우리 아래판 충격량과 같은 자리) ③ **평면변형을 명시** (그들 미기재 · 우리 2D 식은 면내 두 성분이라 등적일 때만 평면변형 J2 와 같다) ④ **탈압 팔 (R4) 등록** = 그들이 낸 넷 (높이 · 입자 평균 응력 · 공극 둘레 응력 · 균열) + 0 꼬리 판정 + 분리된 접촉 수 · S/F 방향 예측 (S 분리 불가) 을 결과 전에 ⑤ µ 0.5 (우리) · 0.2 (그들) · 0 세 팔이면 마찰 몫과 되튐 잠금 (`pycompact2025_dem_mpfem_workflow` §9.2) 이 보인다.
> · 우리에게 없는 것 (리포 기록으로 확인): 하중을 0 까지 뺀 탈압을 MPM 으로 푼 적이 없다 — 2D 는 탈압 = 단계 6 · 미수행 (`docs/reviews/dem_suyoung_stage01_20261113/README.md` · `docs/reviews/dem_suyoung_sf2d_development_20261116/README.md`) · 3D 는 hold = 판 고정 이완 · 입자별 평균 응력 · 공극 둘레 응력 판독기도 없다.

> 2026-11-25 추가 — `huang2017_mpfem_2d_binary_al_sic_hard_soft_compaction` [Huang17AlSiC] 에서 흡수할 것 (값 전이 0): ① **S/F 벤치마크에 무작위 (DEM 충전) 배열 팔** — 정렬 배열은 미끄럼이 대칭으로 막혀 µ 효과가 거의 없다 (그림 3 ↔ 그림 4) → 다음 등록에 '정렬 배열에서 S ≈ F = 기대값' 을 결과 전에 적는다 [추정] ② FE 팔 위쪽 칸 = 지름당 ≈39 요소 (다시 메시를 쓰면 수렴 사다리 계열을 따로 적는다) ③ MPM ② 설계 메모에 인용 — 단단한 상을 (탄성) 변형체로 두면 단단–단단 사슬이 하중을 진다 · 후보 A (움직이는 강체 AM) 는 응력장이 없으니 하중 몫을 접촉 충격량으로 읽는다 ④ Heckel 맞춤 구간 · 압력 정의를 결과 전에 맞춘다 (이 논문 50–250 MPa 는 그림으로만).
> · 우리에게 없는 것 (확인): 단단한 상이 변형체인 MPM 팔 (지금 AM = 얼린 장애물 · 후보 A = 강체) · 상별 변형 에너지 장부.

> 2026-11-25 추가 — `li2022_mpfem_3d_soft_hard_composite_compaction_vibration_unloading` [Li22MPFEM3D] 에서 흡수할 것 (값 전이 0): ① 탈압 팔 (R4) 판독에 **입자 안 응력 단면** (가운데 0.5 지름 · 세 축 · 하중 ↔ 탈압) 과 **표면 최대 절점 이력**을 넣는다 (입자별 장 F 가 생기면) ② 탈압 상태를 '벽 구속 하중 0' ↔ '배출' 로 나눠 적는다 (이 논문은 앞쪽만 · 표면 최대 응력이 −2 … −9 % 만 빠진다) ③ FE 팔이 정칙화 Coulomb 를 쓰면 붙음 경계 rv_cnst 를 결과 전에 적는다 ④ 3D MPFEM 검산 상자는 수십 구 자릿수에서 시작 (이 논문 ≈50 · 구당 ≈12.5 요소/지름).
> · 우리에게 없는 것 (확인): 입자 안 응력 단면을 낼 수 있는 이산화 (3D MPM 은 SE 한 장 · DEM 은 입자 안 응력 없음) · 3D 탈압.

> 2026-11-25 추가 — `singer2022_partitioned_mpm_dem_coupling_kratos` [Singer22] 에서 흡수할 것 (후보 A 설계 · 값 전이 0): ① 후보 A 설계 문서에 **결합 꼴 비교표** (단일 격자 결합 ↔ 분할 결합 · 힘이 들어가는 자리 · 반복 유무 · 같은 Δt 가정) ② '큰 강체 = 합력 하나' 를 2D 단위 시험으로 (강체 원판 하나를 무른 연속체에 눌러 박고 접촉 노드 수 · 스밈 깊이를 지름당 칸 수로) [제안] ③ Kratos 를 쓰면 버전 · 응용 이름 · 입력을 먼저 고정 (논문은 Version 8.0 Zenodo 를 인용 · 응용 이름 미기재 · 이 카드는 저장소 미열람) ④ 경계 입자 방식은 처음 외곽만 따라간다 — 압밀 중 새로 생기는 SE–AM 면을 담는지 근거 없음 [추정].
> · 우리에게 없는 것 (확인): 움직이는 강체 AM 과 SE 연속체의 결합 코드 (지금 AM = 얼린 장애물 · 하중 0 · MPM DO-NOT ②) · 암시 준정적 MPM.

> 2026-12-08 추가 — `patra2026_imaging_segmentation_reconstruction_transport_review` [Patra26] — **실영상 분할 경로가 통째로 없다**: 우리 기하는 전부 합성 (DEM 좌표 · MPM 상 격자 = 리뷰 Table 2 의 '물리 기반' 행).  리뷰가 정리한 획득 (XCT · FIB-SEM · SEM) → 분할 (임계값 · U-Net) → 3D 재구성 → 기술자 (EDT 입경 · Feret · 복셀 기공률) 를 우리 침대와 같은 규칙으로 돌릴 도구 · 자료가 없다 → 11-13 세미나 피드백의 단면 대조 · Ⓐ DEM 신뢰성의 SEM 단면 요청보다 '같은 분할 규칙을 DEM/MPM 단면에도 적용' 하는 규약이 먼저.  후속 읽을거리 (카드 없음): [110] Li, Deng, Liu, Hu 2026 (*ACS Energy Lett.* 11, 4334 — ASSB 양극 U-Net + GNN 그래프 = 우리 접촉망과 같은 표현) · [106] Hwang 2025 (*Small* 21, 2410016 — ASSB 복합양극 ML 분할).
> · 리뷰의 DEM 서술 (*"force balance … to prevent overlaps"* · p.17) 은 우리 DEM (연화 E_eff 1.35 GPa 로 겹침을 소성 대리로 허용 · ε_sphere 관례) 에 해당하지 않는다 — 우리 DEM 설명에 이 리뷰를 인용하지 않는다.

> 2026-12-21 추가 — `raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox` [Ray25] (Raynaud … Clark (SINTEF) · arXiv:2512.17933v2 · 2026-06-11 · 프리프린트 · 소프트웨어 논문 · DFT 0 · DEM 0 · **값 전이 0**) — DFN 바탕 MATLAB 유한체적 셀 모델 도구 BattMo (MRST 위 · 전기화학-열 결합 · 코인 · 파우치 · 젤리롤 3D + P2D/P3D · 자동미분 + 수반 기울기 보정 · 계산 그래프 모델 · JSON + BattINFO 입력) · 원문에 식 · 검증 · 성능 숫자 0 · 고체 전해질 · 입자 접촉 · 적층압 0 회.  흡수할 것 (위치만): ① M5 / T8 (P2D 파라미터 export) 넘김 꼴 후보 — 'JSON 스키마 + BattINFO' (스키마 항목은 원문 0 · 저장소 문서 대조 뒤) ② STEP4 의 둘째 연속체 셀 모델 대조 후보 (PyBaMM 다음 · Python 은 PyBattMo = Julia 판 감싸개) — 같은 문제 대조 숫자가 없으니 '검증된 기준' 으로 부르지 않는다.
> · 우리에게 없는 것 (확인 범위 = 이 카드): 전고체 DFN (단일 이온 전도 · 입자 접촉 저항 · 적층압) — BattMo 원문도 이것을 안 준다 → 단계 7 결과를 셀로 넘기려면 모델 수정이 필요할 가능성 (카드 §9-4 · 원문 밖 확인 필요).

> 2026-12-21 추가 — `planden2025_pybop_battery_model_parameterisation_design_optimisation` [Plan25PyBOP] (Planden · Courtier · Robinson · Khetarpal · Brosa Planella · Howey · J. Open Source Softw. 10(116), 7874 · 2025 · 소프트웨어 논문 · DFT 0 · DEM 0 · 실험 0 · **값 전이 0**) — PyBaMM 연속체 전지 모델 위 매개변수 추정 (최적화 12 종 · PINTS MCMC 17 종) · 설계 최적화 · EIS 주파수 영역 맞춤 파이썬 패키지 · 시연은 SPM · SPMe 합성 자료 되찾기 (확산계수 3.3e-14 m²/s · 접점 저항 10 mΩ · 사후 95 % 구간 폭 3.4 % · 6.3 % [판독 벡터]) 와 양극 두께 × 활물질 분율 설계 (339.2 → 381.9 Wh/kg [인쇄]) 뿐 · 고체 전해질 · 입자 접촉 · 적층압 0 회.  흡수할 것 (절차만): ① 단계 4 의 σ_y · E_eff 맞추기 보고에 **'맞출 값 × 다른 손잡이' 비용 지형** 한 장 (원문 Fig. 2 ↔ 3: 1C 방전 하나는 확산계수 방향으로 열린 골짜기 · EIS 는 닫힌 띠 [판독 눈]) 과 **사후 구간** (Fig. 7) — 조건 R5 '모델마다 하나' 의 식별성 점검 꼴 ② M5 / T8 export 에 **'어느 모델로 맞췄나' 칸** — 원문 p.3 *"different model structures will lead to different parameter estimates … for parameters-in-common"* (시연 · 인용 없는 주장) ③ STEP4 PyBaMM 대조 (`scripts/step4_pybamm_anchor.py`) 를 맞춤 · 불확도까지 넓힐 때 PyBaMM 에 그대로 얹는 도구 후보 — [Ray25] BattMo 는 모델을 새로 짜는 쪽 · 둘 다 같은 문제 대조 숫자 0.
> · ⛔ 인용 금지 · 한정어: 합성 잡음이 본문 '2 mV' ↔ 그림 5 mV (Fig. 7 참값 선 5.00 mV · Fig. 4 끝 RMSE 5.3 mV · 로그 우도 산술) · 지형 색 띠 값 (비용 정의와 안 맞고 단위 없음) · 12 최적화기 순위 (방법마다 1 회 · 하이퍼파라미터 미기재) — 카드 §10.

## G. AM 입자 **내부**(sub-particle) 미세구조 — 우리 축 **아래 한 칸**, 접점은 방법론뿐 (2026-08-25 신설)

> **왜 새 축인가**: A(압밀/porosity) · B(전달 삼중항) · C(역학/morphology) · D(패킹) 는 전부 **입자 여러 개 =
> 전극 스케일**이다. 입자 **한 개 안의 grain 배열·결정방위·GB 손상**을 다루는 문헌이 들어올 자리가 없었다.
> 억지로 C 에 넣으면 "morphology" 라는 낱말만 같고 스케일이 달라 축이 오염된다.
> ⛔ 이 축은 **`comparison_vs_ours.md` 의 DFT 물성축 A–I 와 무관**하다 (밴드갭·E_a·σ_ion·ICOHP 없음).

```
DFT/MLIP  :  원자·셀            → 밴드갭 · E_a · ICOHP · ESW      (comparison_vs_ours.md)
─────────────────────────────────────────────────────────────────
축 G (신설):  입자 1개 안        → grain 배열 · 결정방위 · GB damage
A–D (기존) :  입자 여러 개·전극  → 패킹 · porosity · τ · σ_eff · 압밀
```

**[Yang26-BML]** `talks/yang2026_ncm_radial_microstructure_ml.md` — **양수영(한양대 BML),
"Multiphysics and machine-learning-guided design of radial cathode microstructures"**
(BML Research Seminar 2026-08-18, 슬라이드 21장 + 40분 16초 녹취). ⚠ **덱 등급 — `talks/README.md`.
게다가 L&F 제공 소재 + 미출판 + 회사가 출판 반대 → 수치 인용 금지.**

- **소재계가 우리와 다르다**: **액체전해질 LIB** (Li‖NCM96 하프셀, PVDF/Super P 94:3:3).
  황화물 ASSB 아님. 발표자 본인도 *"전고체보다는 LIB 로 진행하는 게 맞는 주제"* 라고 말했다.
  ⇒ **같은 표에 우리 LPSCl 수치와 섞지 말 것.**
- **🚩 이름이 같고 뜻이 다른 것 — `D₅₀`**: 저쪽은 **2차 입자 1개의 지름(설계 입력, 10–15 µm,
  L&F 공정 제약)**, 우리는 **분말 PSD 중앙값(측정 요약값)**. 나란히 쓰면 안 된다.
  굳이 쓰려면 `D50^(particle,design)` 으로 구분.
- **파라미터가 겹치나 → 사실상 안 겹친다.** 저쪽 5개 중 `D₅₀` 만 이름이 같고 뜻이 다르며,
  `D_seed · W_seed · W_radial · AR` 은 **입자 내부 grain 기술자**라 우리 DEM 에 대응량이 없다.
- **⛔ 우리 데이터에서 뽑을 수 있나 → 없다.** 우리 DEM 은 입자를 **구/강체**로 다뤄 **내부 grain
  구조 자체가 없다.** LIGGGHTS dump 에 `D_seed/W_seed/W_radial/AR` 에 대응하는 필드가 존재하지
  않는다. 게다가 **repo 에 `tools/liggghts*` 가 현재 없다**(`tools/` 31개 항목 전수 확인,
  2026-08-25) — DEM 축은 지금 **문헌·설계 문서만** 있고 실행 코드가 없다.
- **⛔ 타깃도 우리에게 없다.** `Q_CC`(P2D/전기화학 모델 필요) · `Damage`(cohesive-zone GB 모델 필요)
  둘 다 미보유. `σ` 는 우리 MPM 이 낼 수 있으나 **입자 내부가 아니라 입자 사이** 응력이다.
- **✅ 실제로 가져올 것 (수치 아님, 양식·규율 3개)**:
  1. **`Fig. 16` 히트맵 양식** — 열 합 100% 정규화 mean|SHAP| (설계변수 5 × 디스크립터 11).
     우리 DEM 민감도(접촉강성·마찰·점착·PSD → porosity/τ/σ_eff)를 **한 장으로** 요약하는 데
     축 이름만 갈아 쓸 수 있다. `bazzoun2025_dem_parameter_sensitivity_assb_cathode` 의
     민감도 결과를 이 양식으로 다시 그리는 게 가장 싼 적용.
  2. **디스크립터를 영역별로 분해하는 습관** (저쪽: particle / seed / radial 3분해).
     우리는 대부분 **전극 전체 평균 1개**만 낸다 → **"분리막 접촉층 / 벌크 / 집전체 접촉층"**
     3분해로 옮기면 **같은 계산에서 디스크립터가 3배**가 된다. 추가 계산 0.
  3. **"경계해 = 제약 신호" 규율** — 저쪽 최적해가 `D₅₀ = 10`(하한 정확히) · `W_radial = 0.302`
     (하한 0.30 근접) 로 **설계상자 모서리에 붙었다.** ⇒ 최적이 아니라 **범위가 물린 것**.
     우리 파라미터 스윕에도 같은 판정 규율이 없다.
- **⚠ 정본이 아니라 덱이라서 못 하는 판정**: "저쪽은 3D 를 안 한다"·"메시 수렴을 안 했다" 같은
  **부재 주장 금지**(`talks/README.md` §3). 덱에 안 나온 것뿐이다.
  단 **발표자가 스스로 인정한 한계**는 인용 가능: *"기계 시뮬레이션은 메시에 의존해서
  [대리모델] 성능이 잘 안 나온다"* (역학 R² 천장 ≈0.89 의 원인).
- **★ 우리 positioning 에 생긴 변화**: `positioning_vs_geodict.md` 의 스케일 사다리에
  **sub-particle 칸이 비어 있었다**는 것이 이 덱으로 드러났다. 우리 DEM 은 이 덱의 입자를
  **점 하나**로 보고, 이 덱은 우리 입자 하나를 **통째로 확대**한다 ⇒ **경쟁이 아니라 상하 맞물림.**
  `kang2025_toughened_bimodal_nca_lzo`(Voronoi 다결정 + cohesive-zone damage FEM, 우리-랩 정본)가
  이 축에서 **덱보다 상위 등급의 정본**이다 — 인용은 그쪽으로.
- **★ 종적 관측점 2개**: `kb/projects/ml_opportunities_from_lab_ppt_2026_07.md` (2026-07-27,
  **모델 315개**, 파라미터 **7개**, "추후 ML 예정") → 이 덱 (2026-08-18, **2500 생성 / 1911 성공**,
  파라미터 **5개**로 통합, **내부 기공 축 삭제**). **4주에 6.1배.** 랩 ML 파이프라인의 실제 속도.
- **➡ cascade(DFT 축) 로의 방법론 이전은 여기 적지 않는다** — 축이 다르므로 별도 카드:
  `kb/methodology/microstructure_ml_transfer_to_cascade_2026_08_25.md`.

**[Sedl26]** `papers/sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile.md` — **T. Sedlatschek, L. Gertlowski,
F. Weber, C. Broeckmann (RWTH Aachen), *J. Power Sources* 681 (2026) 240276** (2026-09-25 추가). 상용 **다결정 NMC811**
전극의 2차입자 **안에서** FIB 로 깎은 push-to-pull 미세인장 (게이지 ≈2.7 µm × 500 nm × 1.3 µm, grain 598 ± 305 nm) + SEM-DIC,
나노압입 교차검증. ⚠ 전극은 액체계 맥락 · 리튬화 상태 한 점 — 단 **기계물성은 전해질 무관**이라 값이 넘어온다 (덱이 아니라 논문 등급).

- **이 축의 첫 정량 앵커** (전부 stated): 입계 강도 Weibull σ_ch **745 MPa** (m 6.91, **n = 3**) · 인장 E **165 ± 7 GPa** ·
  나노압입 E **138 ± 24 GPa (n = 29, ν 0.32 가정)** · 파괴변형률 **≈0.4 %** · 유도 G 0.53 J m⁻² · S_gb 521 GPa µm⁻¹
  (⚠ 둘 다 **빌린 K 0.271** 에 매임). 압축·인장 모두 **취성 + 입계 파괴 지배**, 입내 파괴는 EBSD 로 2 grain 뿐.
- **✅ 우리 입력으로 넘어오는 것 (값)**: E_AM 140 GPa = 압입 평균 **+1.4 %**, Hertz 가 보는 E/(1−ν²) 로 **−2.9 %** ⇒
  **AM_P(다결정) 입력의 교체 출처** (SELF-51). AM–SE 접촉 E* 에는 0.03 % — AM 값은 사실상 AM–AM 접촉에만 걸린다.
  ⚠ **AM_S(단결정 규약)는 대상 밖** — 이 논문이 인용한 치밀/단결정 값은 168–249 GPa.
- **⚠ 층 구분 1 — 모듈러스**: 138–165 는 입계를 포함한 **집합체(aggregate)** 값. 입자를 한 덩어리로 보는 우리 DEM 엔 맞지만,
  grain 을 해상하고 GB 스프링을 **따로** 넣는 모델 (A10 poly 의 미래 판 · 문헌 Voronoi CZM) 의 grain 에 넣으면 GB 순응성
  **이중계상**. 우리 산술: S_gb × d_grain ≈ 312 GPa 를 grain 168–249 와 직렬로 두면 ≈125–139 GPa (카드 §13 D17, 자릿수 점검용).
- **⚠ 층 구분 2 — 강도**: 745 MPa 는 **무결함 ≈1.8 µm³ 체적의 입계 강도**. DEM **입자 파쇄** 기준으로 쓸 스케일은 입자 단위
  압축 강도 (이 논문이 인용: NMC811 172.8–210.6 · 207 MPa, NMC111 188 MPa) — 저자 설명: 삼축성 · 표면 · 크기효과로 ≈4×.
  m 6.91 체적 스케일링만으로 10–19 µm 입자에서 2.3–3.0× (우리 산술).
- **⚠ 우리 H_AM 에 대한 반증 신호**: 이 논문이 인용한 NMC 경도 **7.8 / 8.9 / 8.6 (NMC532 2차입자) · 14.2 GPa (NMC811 펠릿)** 는
  `am_load_balance_jam.py` 의 *"NCM811 압입 경도 문헌대 ≈ 3~6 GPa"* 와 **하나도 겹치지 않는다** → *"역산 3.85 = 문헌대 안 ✓"*
  판정 보류 (모델 두께 수치는 VACUOUS 기록대로 H_AM 에 둔감 — 흔들리는 것은 "문헌 앵커 = 비순환" 논거).
  ⚠ 그 모듈 자신의 등록 규칙이 *"역산값이 그 밴드 밖이면 모델이 틀린 것"* 이다 — [27]–[29] 원문이 7.8–8.9 GPa 를 확인하면 역산 3.85 는 그 규칙으로 기각.
- **K_IC 는 이 논문이 출처가 아니다** — 0.271 MPa√m 은 Sharma 2023 [23] 차용 (제목상 **단결정** NMC). 우리 poly 0.3 과 +11 %,
  single 1.0 과 3.7×. 원문 [23] · Stallard 2022 [30] 을 먼저 읽을 것.
- **흡수 목록**: ① Table S2 E_AM 문장 (카드 §7.7 — ⛔ "140 GPa [Sedl26]" 금지: 140 은 논문에 없다) ② H_AM 문헌대 재확정
  ③ A10 `--poly-mode expand-void` 개시 한정어 후보 = 파괴변형률 0.4 % · 입계 지배 ④ 미래 GB-해상 모델의 견인–분리 세트
  (σ_c 745 MPa · G_c 0.53 J m⁻² · δ_c ≈ 1.4 nm, 빌린 K 한정어와 함께).

**[Xu17-NMC]** `papers/xu2017_nmc532_nanoindentation_modulus_hardness_toughness.md` — **Xu, Sun, de Vasconcelos, Zhao,
*J. Electrochem. Soc.* 164, A3333 (2017)** (Purdue) (2026-09-25 추가; 원장 **SELF-51** 원문 대조).  ★★★ **[Sedl26] 의 짝** —
[Sedl26] 이 2차 인용한 *"143 GPa · 8.6 GPa [29]"* 의 **원문이 이 논문**이다 (stated 142.5 ± 11.3 · 8.6 ± 1.3; 143 은 반올림).
[Sedl26] = **NMC811 · 입계 강도 · 압입 E**, 이 카드 = **NMC532 · E·H·계면 K_c 를 SOC·사이클의 함수로 + 같은 분말의 치밀 펠릿 대조**.
- **무엇을 쟀나**: 상용 **NMC532** 전극의 연마 단면에서 **지름 > 10 µm 이차입자 중심**을 Ar 글러브박스 나노압입 —
  Berkovich·Oliver–Pharr·1 mN·배치당 15입자 → **pristine E 142.5 ± 11.3 · H 8.6 ± 1.3 GPa**; cube-corner·pop-in → **계면 K_c 0.102 ± 0.03 MPa·m^½**.
  같은 분말의 **치밀 소결 펠릿 177.5 ± 19.5 · 12.6 ± 1.4 · 0.309 ± 0.04**, DFT E **190.0** (Table 1).
- **축 G 에 주는 것 = "입자 내부 입계가 입자를 무르고 약하게 만든다" 의 크기**:
  E ×0.80 · H ×0.68 · **K_c ×⅓** (이차입자 ÷ 펠릿).  균열은 **입계를 따라 꺾인다** (Fig 7a).  압흔(≈ 0.5 µm) ≈ 1차입자(≈ 1 µm) 라
  **"입계를 포함한 국소 응집체" 값**이다 — 단결정도, 이차입자 전체의 압괴 응답도 아니다.
- **열화 궤적 (액체 반쪽셀 · 4.3 V · C/5)**: 탈리튬화(4.3 V, 저자 표기 Li₀.₅) **E −22 % · H −17 % · K_c −43 %** /
  100 사이클 **E −25 % · H −24 % · K_c −65 %**, **첫 사이클이 최대 계단** (E −13.5 %, 판독).
- **우리와 같은 점**: DEM 입자 한 개 = **이차입자 한 개** 라는 우리 규약에서 **E_AM 은 "응집체 부류"** 여야 한다 — 우리 **140 GPa 는
  이 논문의 142.5 ± 11.3 과 −0.22 SD**.  같은 논문의 1 : 1.25 : 1.33 (응집체 : 펠릿 : DFT) 이 *"140 (우리) vs 175 (Kang NCA, 가정)
  = 부류 차"* 판정 (`docs/nca_material_preset.md`) 을 **한 논문 안에서** 뒷받침한다.
- **다른 점 / 왜**: ① 조성 **NMC532 ≠ 우리 NCM811** ② **ν 는 0.3 가정** (우리 0.25 — *"(Xu 2017)"* 귀속은 오류) ③ **H_AM 6.0 은 여기서
  안 나온다** (pristine −2.0 SD; 6.0 은 100 cyc 6.5 · SOC100 7.1 쪽) ④ **K_IC_AM_P 0.3 은 이 논문의 *펠릿* 값** — *이차입자*는 0.10.
  ↳ 같은 그룹·같은 pop-in 법의 NMC811 값 **0.271** (Sharma 2023 = [Sedl26] 의 [23], 펠릿인지 단결정인지 [Sedl26] 도 판정 불가 · 미보유) 까지
  나란히 두면 **우리 0.3 은 "치밀체(펠릿/단결정) 급" 0.27–0.31 에 앉아 있고, 이차입자 입계 급 (0.10) 이 아니다**.
- **⚠ 통제 경고 (차이를 주장하기 전에)**:
  (a) **스케일** — sub-µm 국소값(h_c ≈ 69 nm @1 mN, 우리 산술).  우리 `am_load_balance_jam` 의 H_AM (플래튼–AM 크라운 접촉압) 이나
  Auerbach 의 구–구 접촉은 **입자 스케일** 양이라 나노 H·K_c 는 그대로 옮길 수 없다 (나노 H 는 **상한 쪽**).
  (b) **방법** — K_c 는 pop-in 길이 h_x 로 균열길이를 **추정** (c 의 ≈ 83 % 가 h_x 항, ±10 nm → K_c −30/+59 %) · 15 중 8–10 사용.
  (c) **전해질** — 액체 LiPF₆ 이력 · 담그기 대조 없음 ⇒ **사이클 열화 크기는 황화물 ASSB 로 옮기지 않는다**.
  (d) **SOC 라벨** — "Li₀.₅" 는 표기, 4.3 V 충전 ≈ Li ≤ 0.41 (우리 산술).
- **판정 · 행동 (비준 대기, 이 항목이 코드를 바꾸지 않는다)**:
  ① E_AM 140 인용 문장 = *"consistent with pristine polycrystalline NMC532 secondary particles, 142.5 ± 11.3 GPa [Xu 2017]"* (조성 한정어 필수).
  ② `fracture_model.py` 의 **K_IC_AM_P 0.3 ↔ 0.10** 은 **P_c 1/8.7** 차 → `fracture_aware_excluded_pct` · `frac_severe_force_pct` 가 걸린
  σ_ionic T1 (β_F) · σ_e 22.5 (β_Fe) 가 흔들린다 ⇒ **두 팔 민감도를 먼저 등록**, 생산값 교체는 1저자 결정.
  ③ `am_load_balance_jam.py` 의 사전등록 밴드 **"NCM811 압입경도 3–6 GPa"** 는 **출처가 없다** — 스케일 명시 구간으로 재등록하거나 밴드 판정 제거.
  ④ `analyze_tabor_regime.py` 의 σ_y,AM = H/3 = 2.0 GPa (H 6.0) 는 이 논문 기준 ≈ 2.9 GPa (H 8.6) — 진단용이라 영향 작음.
  ⑤ A10 `cycle_contact_ledger` poly 입계 열화 (ASSUMED-FORM) 에 **형태** (첫 사이클 계단 + 완만한 감쇠) 만 참고 — **크기 전이 금지**.

**[Stallard22]** `papers/stallard2022_cathode_mechanical_properties_review.md` — **J. C. Stallard, L. Wheatcroft, S. G. Booth, R. Boston,
S. A. Corr, M. F. L. De Volder, B. J. Inkson, N. A. Fleck (Cambridge + Sheffield), *Joule* 6, 984–1007 (2022)** (2026-09-26 추가; 원장 **SELF-51**).
**리뷰 — 자체 측정 0, 전 수치 2차 인용**.  [Sedl26] 이 [30] 으로 인용한 *"estimation made by Stallard et al."* 의 원문이자, 이 축 (G) 에 **해석 틀 하나**를 준다:
**입자 안의 E · H · 인성은 "몇 개의 결정립과 입계를 건드리느냐" = A_P^½/d 로 정해진다.**
- **축 G 에 주는 것 — 3단계 틀 (Fig 8 · 9, p. 994–996)**: Stage I (압흔 ≪ 결정립, 전위 소성) → II (압자 근처 입계 균열) → III (부서진 결정립의 **입상 유동**, H = 입상체 응집 강도).
  NMC 자료는 A_P^½/d 로 한 곡선에 모이고 **> 0.1 에서 E·H 동반 하락** (입계 파쇄).  vector-read: NMC532 이차입자 **E 143 → 51 · H 11.7 → 3.2 GPa**, 펠릿 **E 210 → 166 · H 11.2 → 6.8**.
  ⇒ [Xu17-NMC] 의 *"응집체 : 펠릿 : DFT = 1 : 1.25 : 1.33"* 은 **고정 비가 아니라 압흔 크기에 따라 움직이는 비**다 (같은 A_P^½ 에서 이차입자/펠릿 ≈ 0.5–0.7).
- **파괴 쪽 (Fig 10 · 11, p. 996–998)**: 입자 인장강도는 **H/3 보다 한 자릿수 이상 낮고** σ_F ∝ d^−½ = 결정립 크기 결함에서 시작하는 취성 파괴.  **σ_F = K_IC/√(π·d/2)** (a = d/2) 등고선으로
  다결정 NMC333 **K_IC 0.05–0.3** 추정 — 이차입자 (Dang 2019, 중앙 185.6 MPa, vector-read) 역산 중앙 **0.19**, 윗수염 **0.300**; 치밀 펠릿 (Huddleston 2020) 0.09–0.14 (우리 산술).
  단결정 쪽 짝은 **LiCoO₂ 큰 결정립 입내 0.2–6.5** 뿐 — *"intergranular toughness is much below the transgranular toughness"* 가 **"충전 시 입계 파괴"** 를 설명.
- **우리와 같은 점**: DEM 입자 = 이차입자 1개 → E_AM 140 은 **이차입자 · 작은 압흔 부류** (Fig 9 파란 계열 = Xu 2017, 우리 식별).  A10 의 *"poly = 입계 내부 void"* 가정과 Fig 5 (비등방 변형 → 입계 균열) 가 같은 그림.
- **다른 점 / 왜**: ① **액체 전용** — Fig 5 의 *"electrolyte-filled fractures"* 는 황화물 ASSB 에서 **공극**으로 남는다 (SE 침투 불가) ② NMC811 역학값 · 단결정 NMC · ν · DFT **없음** ③ 계열↔문헌 미표기 (Fig 7 · 9).
- **⚠ 통제 경고 (차이를 주장하기 전에)**:
  (a) **크기 의존 값의 대표값은 없다** — H·E 는 A_P^½/d 를 병기해야 의미가 있다.  우리 **H_AM 역산 3.83–3.85** 는 NMC532 이차입자의 **stage III (A_P^½/d ≈ 3.1)** 값과 같다 — 그러나 **사후 부합**이다 (밴드 등록 당시 출처 없음).
  (b) **K_IC 는 추정** — a = d/2 가정 (a = d 면 ×1.41) · Hiramatsu–Oka 2.8 인자 (불규칙 조각용) · 하한 0.05 는 본문이 추세에서 뺀 고기공 펠릿이 정한다.
  (c) **헤르츠 AM–AM 접촉 ↔ Berkovich 압입** — 스케일은 비교할 수 있지만 (F 0.1–10 mN → √π·a 0.24–1.12 µm, A_P^½/d ≈ 0.25–2, 우리 산술) 응력장이 달라 **기전 전이는 아니다**.
- **판정 · 행동 (비준 대기, 이 항목이 코드를 바꾸지 않는다)**:
  ① `fracture_model.py` K_IC_AM_P 0.3 라벨 = *"Stallard 2022 추정 범위 (0.05–0.3, NMC333, a = d/2) 의 상한"* · **{0.10 · 0.19 · 0.30} 민감도 팔 등록** (교체는 1저자 결정).
  ② K_IC_AM_S 1.0 = **"Assumed" 유지** (NMC 단결정 근거 없음 — σ_F 186 MPa 에서 결함 9.2 µm 를 요구, 우리 산술).
  ③ `am_load_balance_jam.py` 밴드 = **"stage-III 압입 경도 (NMC532 이차입자 3.2–5.5 GPa)" 로 런 전 재등록** — 과거 PASS 의 소급 정당화 금지.  이 H_AM 은 **AM 하중분담 ②** 의 양이다.
  ④ `analyze_tabor_regime.py` σ_y,AM = H/3 — 리뷰는 인장강도가 H/3 보다 **10× 이상 낮다**고 강조 → "압축 소성의 대용" 한정어 추가.
  ⑤ 강도 기준 입자 파쇄를 넣는다면 식 4 (σ_F = 2.8 P_C/(π d²)) + NMC333 중앙 185.6 MPa → **0.208 mN·(d/µm)²** (d 5 µm 5.2 mN vs Auerbach 개시 K 0.3 0.60 mN) · NMC811 값은 Wheatcroft 2023 원문 후.
**[Sharma23]** `papers/sharma2023_nmc_single_crystal_anisotropic_nanoindentation.md` — **N. Sharma, D. Meng, X. Wu, L. S. de Vasconcelos, L. Li\*, K. Zhao\*,
*Extreme Mech. Lett.* 58 (2023) 101920** (Purdue · SJTU) (2026-09-26 추가; 원장 **SELF-51** — [Sedl26] 이 [23] 으로 2차 인용한 *"230 GPa · 14.2 GPa · 0.271 MPa√m"* 의 원문).
**[Xu17-NMC] 와 같은 Zhao 그룹 · 같은 글러브박스 나노압입 · 같은 pop-in 법** — 세 카드를 합치면 **결정립 ↔ 치밀 소결체 ↔ 이차입자 계면** 이 한 방법으로 이어진다.
본문 8 pp + SI 7 pp 전부 실독, 그림·표 12장 수동 재크롭, 판독 재현 `tools/litdb/sharma2023_verify.py`.

- **무엇을 쟀나**: (i) **단결정 NMC622 분말**을 볼밀·성형 (4 톤, Ø13 mm)·대기 소결 (≈120 → 450 → 880 °C 단계, 3 °C/min; Fig 2c 판독) 해 결정립을 키운 **펠릿**에서, 결정립 108 개에
  Berkovich **CSM 200 nm** + **같은 자리 EBSD 방위** → Vlassak 이방 압입 역산 → **C₁₁ 194.89 · C₁₂ 133.74 · C₁₃ 11.85 · C₁₄ 8.61 · C₄₄ 74.14 · C₃₃ 177.24 GPa**
  → VRH **E 140.16 GPa · ν 0.253**; 압입탄성률 기저면 **172.2** ↔ 기둥면 **127 GPa** (Fig 5b).  (ii) 소결 펠릿 **NMC111 · 622 · 811** (+ 선행 NMC532 재수록) 의
  **M_exp 192.78 / 200.81 / 150.88 / 229.9 GPa** · **H 9.37 / 14.29 / 9.92 / 14.17 GPa** · cube-corner pop-in **K_c 평균 0.162 / 0.296 / 0.258 / 0.271 MPa m^½** (Fig 6).
- **축 G 에 주는 것 = 입자 아래 한 칸의 "결정 한 알" 층**: [Sedl26] (입계 · 응집체) · [Xu17-NMC] (이차입자 국소 · 펠릿) 에 **단결정 결정립의 탄성 이방성 (±15 % 압입탄성률, NMC622)** 과
  **K_c (NMC622 결정립 0.258 · NMC811 펠릿 0.271)** 이 붙는다.  같은 방법의 서열: **결정립·치밀 펠릿 0.26–0.31 ≫ 이차입자 계면 0.10** — **"입계가 인성을 ⅓ 로 깎는다"** 가 한 그룹 안에서 선다 (조성은 섞여 있다).
- **우리와 같은 점**: ★ 우리 **E_AM 140 · ν_AM 0.25 = 이 논문 NMC622 VRH 쌍 (140.16 · 0.253) 과 −0.10 % · −1.2 %** — 원출처 후보 1순위 (리포 이력으로 확인 불가).
  상태도 같다 — **pristine · 전기화학 이력 없음** ([Xu17-NMC] 의 SOC·사이클 교란이 없다).
- **다른 점 / 왜**: ① 그 140 은 **NMC622 결정립의 등방 평균** — NCM811 도 이차입자도 아니다 ⇒ [Xu17-NMC] 의 *"140 = 응집체 부류"* 는 NMC532/811 과의 정합으로는 옳지만
  **값만으로 부류를 판정할 수는 없다**.  NMC811 치밀체는 이 논문 기준 M 229.9 → **E ≈ 206–230** (정의 모호) = AM_S 에 쓰면 ≈ 1.5×.
  ② **K_IC_AM_S 1.0 은 이 논문의 3.7–3.9×** (NMC622 결정립 0.258 · NMC811 펠릿 0.271) → Auerbach P_c × 0.067–0.073.  ③ **H 9.4–14.3 GPa** — "3–6 문헌대" 는 작은 압흔
  (stage I) 부류로는 반증; 밴드 안의 값은 다른 양뿐 — stage-III 압입 (Stallard 리뷰의 NMC532 3.2–5.5, 2차) · 입자 파괴 명목 접촉압 ([Wheat23] NMC811 H_f 3.6 ± 0.9).
  ④ 우리 SC/PC K 비 3.33 (→ P_c 11×) ↔ 같은 법의 문헌 비 **2.5–2.7 (→ 6.4–7.1×)** — 방향은 맞고 **두 절대값이 모두 ≈ 3–4× 크다**.
- **⚠ 통제 경고 (차이를 주장하기 전에)**:
  (a) **C_ij 는 비유일 적합** — 자리마다 스칼라 1 개 (M_exp) 로 미지수 6 개, 초기값 미보고; 판독상 C₃₃ 상자가 ≲ 1 GPa 로 뭉침.  그 C_ij 가 주는 방향 영률은 **c축 176 > 기저면 100**
  (우리 산수) 으로 층상 산화물 통념의 반대 ⇒ **방향 강성은 쓰지 말고 VRH 평균만**.
  (b) **230 은 영률이 아니다** — 소결 펠릿의 **방위 평균 압입탄성률**, 그리고 SI Table S2 의 M_exp 식이 E 꼴인데 E′ 로 쓰이는 **정의 모호** (ν 미기재).
  (c) **조성 비교가 통제 실험이 아니다** — 622 만 시료 이력이 있고 111·811 은 "sintered pellets" 뿐, 532 는 선행 재수록 (N 25).
  (d) **K 는 방법 조건부** — h_min 50 → 150 nm 에 분포 봉우리 0.20 → 0.32 (SI Fig S1 판독), ± · N 미기재, 전단띠 (Fig S3) 가 LEFM 가정을 약화.
  (e) **스케일** — 압흔 1.5–2.5 µm 가 결정립 ≈ 9 µm 안 (NMC622): 입자 스케일 접촉·파괴 (Auerbach 원뿔균열) 와 **다른 양**, 나노 H 는 입자 지지압의 **상한 쪽**.
- **판정 · 행동 (비준 대기, 이 항목이 코드를 바꾸지 않는다)**:
  ① ν_AM 0.25 라벨 = *"≈ 0.253 (VRH, NMC622) [Sharma 2023]"* — **값 불변, 라벨만** (`docs/Reviewer_Defence_Notes.md:114` 의 *"(Xu 2017)"* 교체).
  ② E_AM: AM_P 는 [Sedl26]·[Xu17-NMC] 유지 · AM_S 는 *"Assumed (= AM_P)"* + **감도 팔 {140, 215}** (압밀 영향 ≈ 0, AM_S 파괴 분류 P_c × 0.65).
  ③ K_IC: **{AM_S 1.0 ↔ 0.26} × {AM_P 0.3 ↔ 0.10}** 감도 팔을 먼저 등록 → `fracture_aware_excluded_pct` · `frac_severe_force_pct` 영향 확인 후 1저자 결정
  (⚠ [Wheat23] 의 실측 분할 하중이 유효 K 0.21–0.37 을 요구 — K 단독 교체가 아니라 A_AUERBACH · Lawn 배수와 **함께** 재보정).
  원고 `docs/paper_brittle_caveat.md` 의 *"K 비 3.3 (Liu vs Quinn) → P_c 11×"* 는 한정어 또는 문헌 비 2.5–2.7 로.
  ④ H_AM "3–6" 밴드 = [Xu17-NMC] 판정 ③ 과 같다 — 작은 압흔 원문이 3편으로 늘었고, **stage-III 부류로 재등록**하는 길은 Stallard 리뷰 카드가 연다.
  ⑤ ⛔ 코드 주석의 *"Quinn 2020 Joule"* 을 이 논문 [31] (A. Quinn … *Cell Rep. Phys. Sci.* 1, 100137 = **EBSD 방법 논문**) 으로 **바꿔 달지 말 것**.

**[Wheat23]** `papers/wheatcroft2023_nmc811_secondary_particle_fracture_insitu_sem.md` — **L. Wheatcroft, A. Bird, J. C. Stallard, R. L. Mitchell,
S. G. Booth, A. J. Nedoma, M. F. L. De Volder, S. A. Cussen, N. A. Fleck, B. J. Inkson, *Batteries & Supercaps* 6, e202300032 (2023)** (Sheffield + Cambridge ·
Faraday FutureCat; 2026-09-26 추가; 원장 **SELF-51** 뿌리 감사 — [Sedl26] 이 2차 인용한 *"207 MPa [38]"* 의 원문).  ★★★ [Sedl26] · [Xu17-NMC] 의 **셋째 짝 —
입자 한 개 *통째* 층**: [Sedl26] = 입계 (≈1.8 µm³ 게이지) · [Xu17-NMC] = 국소 압입 (sub-µm) · 이 카드 = **2차입자 전체가 쪼개지는 하중**.
- **무엇을 쟀나**: 상용 **다결정 NMC811** (Targray; D 6–18 µm, 1차 0.5–1.5 µm) 2차입자 하나씩을 SEM 안에서 **원뿔-구형 다이아몬드 팁 (R 0.71 µm)** 과
  **평판**으로 압축 (Alemnis · 하중제어 0.1 mN/s) → **σ_F = P_f/D²** (명목, 계수 1 — 식 (1) *"σθθ ≈ P/D²"*). pristine · 전극 추출 · 전해질 노출 · 액체 반쪽셀
  3 사이클 뒤 3.0/3.4/3.9/4.3 V. ABAQUS 응집영역 FE (σ₀ 200 MPa **입력**, K_IC 0.05–0.2 **밴드**).
- **수치 (stated)**: pristine **평판 207 ± 49 · 원뿔 67 ± 21 MPa** · 전극 추출 64 ± 22 · 3.0 V 36 ± 15 · 3.4 V 46 ± 15 (결론 ±19) · 3.9 V 21 ± 12 · **4.3 V 11 ± 4** ·
  SI **H_f** (파괴 순간 P_f/A) pristine **3.6 ± 0.9** → 4.3 V 0.5 ± 0.3 GPa · XCT: > 15 µm 입자의 **9.3 %** 가 비순환 전극에서 이미 > 2 µm 균열.
  ± 는 **SD** (정의 미기재 — 그림 재구성: 분모 N 판이 여섯 군 전부와 맞는다).
- **축 G 의 층 사다리** (카드 §7.5): 745 (입계 무결함, [Sedl26]) → ≈285–320 (FE 로 환산한 입자 파괴 시 최대 탄성 인장, derived) → **207 (평판 명목)** ≈ 200 (FE σ₀ 입력) →
  **67 (원뿔 명목)** → 36 (3 사이클) → 11 MPa (4.3 V). 745/207 = **3.6** = [Sedl26] 의 *"≈4×"* 와 정합.
- **우리 DEM 파괴 판정에 대면 (derived, 가정 = DEM 접촉력 ≈ 두 점 지름 하중)**: Auerbach·Lawn 사다리 (A 200 · K_P 0.3 · E* 74.67 GPa) 를 명목응력으로 —
  onset 12 · multicrack 36 · **fragmentation 133** · pulverization 386 MPa (R 5 µm; R 6 µm 는 10 · 30 · 110 · 321). **fragmentation 이 두 실측 (67 · 207) 사이** ⇒
  현 K_P 0.3 은 이 논문과 모순되지 않는다. 역으로 fragmentation = 실측 분할이면 유효 K **0.21–0.37**; **K 0.10 ([Xu17-NMC]) 단독 교체는 fragmentation 을 14.7 MPa 로
  끌어내려 실측의 1/4.5–1/14** — pop-in 계면 K_c 와 Auerbach 유효 K 는 **다른 양**이다.
- **★ 코퍼스 대조 (작업 브랜치 `docs/data/case_master.csv`, 읽기만)**: AM_P–AM_P **중앙 접촉 F/D² 중앙 109 MPa** (120 케이스; 25–75 % 75–134; F/P_c 중앙 10.6) —
  **원뿔 기준이면 86 %, 평판 기준이면 2.5 %** 의 케이스에서 중앙 접촉이 분할 강도를 넘는다 ⇒ **접촉 기하 선택이 곧 결론**. 매끈한 구–구 (R* ≈ 2.5–3 µm) 는 평판 쪽,
  1차입자 돌기 (≈0.25–0.75 µm) 는 팁 (0.71 µm) 쪽 — 둘 다 들고 가야 한다.
- **⚠ 통제 경고 (차이를 주장하기 전에)**: (a) **고립 입자 · 두 점 하중** ↔ 우리 다접촉 (분할 하중이 배위수에 따라 달라질 수 있음 — 논문에 없음) (b) **명목 강도**
  (진응력은 기하에 따라 0.79–4.77 × P/D², Fig. 3c 판독) (c) **원문 내부 불일치 6건** — 본문 n (6) ↔ 그림 n (8/8/15/8), 3.4 V ±15 ↔ ±19, **Fig. 3e 평판 D ≠ Fig. 2f**
  (평균 ≈184 vs 207), FE 입력 본문 ↔ SI Table S1, XCT 검출한계 1 ↔ 2 µm, S4 D 좌표 (d) **액체 LiPF₆ 순환** — 순환값의 ASSB 전이 미검증 (e) **K 출처 아님** —
  FE 밴드뿐이고 원뿔 실측 11/15 가 K 0.05 곡선 아래.
- **같은 그룹 리뷰와의 연결** (`stallard2022_cathode_mechanical_properties_review`, 같은 날 정본): 리뷰의 Brazil-nut 식은 **σ_F = 2.8 P_C/(π d²)** (계수 0.891) — 이 논문은 계수 **1** 이라
  같은 그룹 두 논문의 강도 규약이 **12 %** 다르다 (207 → ≈184). 리뷰의 K 추정 틀 (σ_F = K/√(π d/2), a = d/2) 로 평판 207 을 되돌리면 K ≈ 0.18–0.32 (d 0.5–1.5 µm) —
  우리 K_P 0.3 은 두 카드 모두에서 **범위의 위쪽 끝**이다.
- **판정 · 행동 (비준 대기, 이 항목이 코드를 바꾸지 않는다)**:
  ① `fracture_model.py` 에 **강도 기준 팔** (σ_nom = F/(2R)² vs 원뿔 66.6·(D/10)^−0.81 / 평판 207 MPa, 선택적 Weibull m 3.6 / 4.9) 을 Auerbach 와 **나란히** 보고 — 두 팔 사이에서
  뒤집히는 지표는 "기하 미결정" 으로 표시. ② K_P 0.3 → 0.10 교체는 A · Lawn 배수를 **이 분할 하중으로 함께 재보정**하는 사전등록 뒤에. ③ H_AM "3–6 GPa" 를
  *"입자 스케일 파괴 제한 접촉압"* 으로 재명명·재등록 (런 전) 할 때 H_f 3.6 ± 0.9 가 그 부류의 첫 실측 — *"압입 경도"* 라벨의 출처는 **아니다**.
  ④ A10 poly 입계 열화의 **SOC 곡선 모양** (입경 보정: pristine → 3 사이클 ×0.49 → 3.9 V ×0.29 → 4.3 V ×0.12) — 크기 전이 금지.

**[Wang27-GNN]** `papers/wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn.md` — **J. Wang, C. He\*, X. Yang, L. Yang, H. Chen (베이징이공대),
*J. Energy Storage* 183 (2027) 125194** (2026-10-27 추가).  ⚠ 원장 `CL-90` 이 철회한 "Wang 2020" 서지와 **무관** — 1저자 성만 같다 (연도 · 저널 · 논문 번호를 함께 적을 것).
- **NCM 입력 출처 사슬에 주는 것**: NCM811 복셀 FE 의 입자 **E 140 GPa · ν 0.30** — 근거 *"Vasconcelos et al. [25,26] … 138.73 ± 18.78 GPa (NCM 입자) · 1.78 ± 0.35 GPa (CB/PVDF)"* (p.4) · **ν 는 출처 없음**.
  [Sedl26] 이 [26] (*Extreme Mech. Lett.* 9, 2016) 을 **NMC532 이차입자 139 GPa · H 8.9** 로 전하므로 138.73 은 NMC532 grid 압입값으로 보인다 (2차 대 2차 · de Vasconcelos 원전 미열람).
- **판정 (비준 대기, 이 항목이 코드를 바꾸지 않는다)**: ① 새 측정이 아니라 **사용례** — 우리 E_AM 140 · ν_AM 0.25 (`input_real_14.liggghts` 29–30 행) 의 출처로 쓰지 않는다 ([Sedl26] · [Xu17-NMC] · [Sharma23] 그대로)
  ② ν 는 "문헌 관행 0.25–0.30" 으로만 (그들 0.30 무출처 · [Xu17-NMC] 0.3 가정 · [Sharma23] VRH 0.253) ③ [25] 의 연도 표기 (이 논문 2018 ↔ [Sedl26] · [Stallard22] 2019) = 원전 확인 전 미정
  ④ de Vasconcelos 2016 EML 원전 = 확보 1 순위 (G 축 "NMC532 이차입자 E" 의 1차 근거) ⑤ 두-상 K 라벨은 E_AM 에 정비례 → 압입 산포 ±13.5 % 가 그대로 계통 불확도 (우리 산술).

**[deVasc16]** `papers/devasconcelos2016_grid_indentation_nmc532_cbpvdf_composite_electrode.md` — **L.S. de Vasconcelos, R. Xu, J. Li, K. Zhao\* (Purdue · ORNL),
*Extreme Mech. Lett.* 9 (2016) 495–502** (2026-11-12 추가 · 후보 표 N-23 · [Wang27-GNN] ④ 의 원전 · [Sedl26] 의 [28]).  **NMC532 · PVDF · CB 90 : 5 : 5 wt% 액체계 양극 (캘린더링 안 함 · 기공 56 %) · 실험만.**
- **원전 확인**: 138.73 ± 18.78 GPa (H 8.89 ± 1.86) = **targeted** 압입 (지름 > 8 µm 입자 한가운데 · 깊이 창 75–150 nm · Berkovich · ν 0.3 가정) — ⚠ 위 [Wang27-GNN] 의 *"NMC532 **grid** 압입값으로 보인다"* 는 방법이 다르다 (같은 논문의 격자 분해 입자 값 = **123.02 ± 20 · H 7.78 ± 1.40**) ·
  1.78 ± 0.35 GPa (H 0.043 ± 0.01) = **따로 만든 CB/PVDF 50/50 wt% 필름 (기공 61 %)** targeted 350 회 — 전극 속 기지 (격자) 는 4.40 ± 2 (2–3 배, 묻힌 NMC 탓 · 저자).
  깊이 의존: E 151.6 (52 nm) → 73.4 GPa (420 nm) · H 9.54 → 5.36 [그림 3c 벡터 판독] — "국소 압입값" 꼬리표가 필요하다.
- **우리에게 (판정 없이)**: E_AM 140 = targeted 의 +0.9 % · E/(1−ν²) −2.0 % · 격자 값 대비 +13.8 % (카드 산술) · H_AM 4.0 / 6.0 (`am_load_balance_jam.py` · `fracture_model.py`) 은 원전 8.89 · 7.78 의 **밖** ([Sedl26] §7.5 · [Xu17-NMC] §7-2 결론을 원전에서 확인) ·
  ⚠ 우리 MPM `ADD_E_NU` 의 **PTFE 1.80 GPa (사용자 지정 · 출처 미기재)** 가 이 논문의 **CB/PVDF 1.78** 과 반올림해 같다 — 같은 뿌리인지 미확인 · 이 논문 값을 PTFE 의 출처로 쓰지 않는다 (61 % 다공 PVDF + CB 필름).
- **2 차 인용 정리**: `shi2019_…` 의 `[2]` 귀속 (E_AM 177.5 · σ_y 12.6 · ρ 4.85) 은 이 논문에 **없다** (ν 0.3 만 해석 가정으로 있음 · ρ_NMC = 4.77) — §A 의 Shi 블록 "오귀속 공산" 확정 · `xu2017_…` 그림 4b 의 CB+PVDF 1.78 · 0.043 은 이 논문 값과 같다.
- **카드 판독 (원문에 없음)**: 그림 3b 막대 단위로 targeted 시험 수 50 · 100 · 150 nm = 70 · 43 · 50 회 · 그림 6 경험 CDF 높이가 전부 1/243 의 정수배 → 통계 분해 표본 ≈243 (그림 5 지도는 121 회) · 표 2 E 값은 그림 6a 맞춤을 재현 (RMS 0.010) · H 값은 6c 를 재현 못 함 (RMS 0.046) · 표 1 h_Al 단위 (0.015 = mm) · CB/PVDF 열 식 1 재현 불가.

**[deVasc19]** `papers/devasconcelos2019_insitu_nanoindentation_nmc532_liquid_electrolyte.md` — **L.S. de Vasconcelos, N. Sharma, R. Xu, K. Zhao\* (Purdue),
*Experimental Mechanics* (2019) 59:337–347** (온라인 2018-11-28 · 2026-11-12 추가 · 후보 표 N-24 · [Sedl26] 의 [27] · [Stallard22] 의 [74] · [Wang27-GNN] 의 [25] · [Kalnaus23] 의 (55)).  **NMC532 (MTI) 응집체 (as-received 이차입자 · PS 기지) · 소결 펠릿 (결정립 3–10 µm) · PVDF · CB/PVDF 필름 — Ar 글로브박스 건조 ↔ 1 M LiPF₆-PC 1 h 담금 · 실험만.**
- **원전 확인**: "113 GPa · H 7.8" = 그림 8 응집체 **건조 · Berkovich 85 nm · 평균** (N 20 · SD 13.3 [카드 판독 · 산술] · ± 미인쇄) · wet 108 · 7.8 · 소결 펠릿 **200 · 201 · H 14.0 · 13.9** (E · H 전해질 무관) · 압입 인성 K_c 응집체 **0.104 → 0.212** (wet · t-검정 p 0.007 · 모세관 다리 가설) · 펠릿 **0.298 · 0.291**.  리튬화 · SOC · 사이클 변화 **없음** (pristine).
  깊이 의존 (그림 7b 벡터 판독): 응집체 128.5 (49 nm) → 113.3 (85 nm 내삽) → 50.4 GPa (508 nm) · 펠릿 211.3 → 205.4 → 169.3 — "국소 압입값 · 85 nm" 꼬리표가 필요하다.
- **우리에게 (판정 없이)**: E_AM 140 = 응집체의 +23.9 % · 결정립 (펠릿) 의 −30.0 % (AM–AM E* +20.3 · −32.1 %) [카드 산술] — AM_P (다결정) · AM_S (단결정) 를 한 값으로 둔 문헌 폭 · H_AM 4.0 / 6.0 은 원전 셋째 (7.8 · 14.0) 의 **밖** — ⚠ 위 [Sedl26] 블록 · §G 의 *"[27]–[29] 원문이 7.8–8.9 GPa 를 확인하면 역산 3.85 는 그 규칙으로 기각"* 의 조건 가운데 'NMC532 원전 셋 확인' 은 채워졌다 ([27] 7.8 · [28] 8.89 · [29] 8.6) · 'NCM811 이차입자 값' 만 남음 ·
  ★ `fracture_model.py` **K_IC_AM_P 0.3 = 이 논문 펠릿 (결정립 안) 0.298** 이고 응집체 (일차입자 계면) **0.104 의 2.9 배** — [Xu17-NMC] (0.309 · 0.102) 에 이어 두 번째 원전이 같은 짝을 준다 (라벨 결정 = 런 전 등록 · 이 문서는 코드를 바꾸지 않는다) · wet 증가분은 ASSB 로 옮기지 않는다 (액체 없음).
- **2 차 인용 정리**: [Stallard22] 그림 12A (110 · 109 · 198 · 198) = 이 논문 그림 8 의 **중앙 [Q1, Q3]** (평균 아님) · 그림 9 NMC532 **E** 곡선 = 그림 7b (A_P^½ = 4.95 h) · 그림 9 NMC532 **H** 곡선은 이 논문에 없다 · 전해질 = propylene carbonate (PC, "polypropylene" 아님) · [Kalnaus23] *"single-crystal 0.3"* = 소결 **다결정** 펠릿 (원문 결론의 *"large single particles"*) · [Wang27-GNN] 의 *"[25, 26] → 138.73 · 1.78"* 중 [25] (이 논문) 에는 두 값이 없다 · `sharma2023_…` 의 NMC532 *"재수록"* 200.81 ± 33.61 (N 25) · 14.29 · 0.296 은 이 논문에 그대로 없다 (펠릿 값과 근접) · 서지 연도 = 2019 (인쇄) / 2018 (온라인) · 호 번호 인쇄 없음 (`wang2027_…` L417 의 "(3) (2018)").
- **원문 안 어긋남 (카드 산술)**: 표 S1 캡션 ρ_PVDF 1.49 ↔ 계산 1.45 (3.8 % 기공이 1.5 %p 움직임) · 본문 CB/PVDF "2.5–2 GPa" ↔ 그림 3d 2.45 · 1.22 · 0.50 · "over 80 % in both" ↔ 50.8 % H −67 % · 그림 4 캡션 [58] ↔ 본문 [61] · h_min 100 nm 와 85 nm 는 결과를 본 뒤 고름 (h_min 50 · 150 nm 민감도로 결론 유지 · 버림 8 · 5 · 6 / 84).

**[Dang19]** `papers/dang2019_nmc111_secondary_particle_flat_punch_fracture_strength.md` — **D. Dang, Y. Wang, Y.-T. Cheng (Univ. of Kentucky), *J. Electrochem. Soc.* 166 (13) A2749–A2751 (2019)**
(2026-11-12 추가 · 후보 표 N-10 · [Wheat23] 의 [21] · [Stallard22] 의 [107] · [Sedl26] 의 [32] 원문).  ★★ [Wheat23] 평판과 **같은 층 (2차입자 통째 분할) 의 독립 자료** — 조성 · 연구실 · 공급사가 다르다.
- **무엇을 쟀나**: 상용 **NMC111 다결정 2차입자 (Umicore)** 하나씩을 **다이아몬드 평판 (명목 Ø40 µm)** 으로 아르곤 글러브박스 안에서 건조 상태로 눌러 (G200 · 하중 제어 1 mN/s) 변위가 튀는 하중 F_c → **S_t ≈ 2.8F_c/(πd²)** (Hiramatsu–Oka · 계수 0.891) · d = 누르기 전 2D 투영 면적 지름.  pristine · 전해액 48 h 침지 · 액체 반쪽셀 첫 탈리튬화 (4.3 V) · 첫 리튬화 (3 V) 네 상태 · **원 자료 129 입자 (SI 표 S2)**.
- **수치 (SI 인쇄)**: Weibull 평균 S_m **188 · 165 · 22 · 70 MPa** (S₀ 205 · 180 · 25 · 77 · m 4.8 · 4.8 · 4.1 · 4.1 · n 33 · 34 · 29 · 33 [행 수]) · Fig. 2a 입자 d 16.2 µm · F_c 73.8 mN (본문).  [카드 산술] pristine 산술 평균 188.3 · 중앙 182.6 · 표 S1 모수 = MLE 재현.
- **[Wheat23] 의 2 차 인용 대조**: *"NMC111 평판 188 MPa"* = 원문 (SI 표 S1 · Fig. 3c) ✓ — 단 **2.8/π 규약** 이라 [Wheat23] 207 (계수 1) 과 나란히 놓으려면 210.9 [카드 산술] → **같은 규약에서 NMC111 211 ↔ NMC811 207 (2 % 안)** = R7 창의 평판 끝이 독립 자료로 굳는다.  [Stallard22] Fig. 10C · 13A 의 상자그림은 원 자료로 재현된다 (pristine 중앙만 185.6 ↔ 182.6 — 카드 문제로 보고).
- **우리 DEM 파괴 판정에 대면** ([Wheat23] §7.3 사다리 · 가정 = 접촉력 ≈ 두 점 지름 하중): fragmentation F/D² 133 (R 5 µm) · 110 (R 6 µm) → pristine Weibull P_f **7.0 % · 2.8 %** · 코퍼스 AM_P–AM_P 중앙 접촉 109 MPa → **2.8 %** (표 S2 33 개 중 그 아래 0 개) · 첫 리튬화 분포면 93 % [카드 산술] ⇒ 평판 끝에서 pristine 성형의 AM_P 분할은 드물고, 원뿔 끝 ([Wheat23] 86 %) 과 정반대 = *"기하 선택이 곧 결론"* 을 독립 자료로 재확인.
- **⚠ 통제 경고**: 고립 입자 · 두 점 하중 · 명목 강도 · NMC111 (우리 NCM811) · E · K_IC · 경도 없음 · 저자 *"at all states … independent of the particle size"* 는 Fig. 3b 판독 d + 원 자료 재분석으로 **pristine 에서만** (기울기 −0.16 n.s. · 첫 리튬화 −0.62 · 침지 −0.29 유의) · 순환 값은 액체 전해질 + NMP 80 °C 추출 · Weibull 추정법 서술 (i/N) ↔ 값 (MLE) 불일치.
- **판정 · 행동 (비준 대기, 이 항목이 코드를 바꾸지 않는다)**: ① [Wheat23] ① 의 강도 기준 팔에서 평판 끝을 이 분포 (S₀ 205 · m 4.8, 2.8/π → F/D² ×1.122) 로 — 규약 열과 함께 ② 확률적 문턱 (m ≈5) 은 등록 뒤에만 ③ Auerbach 크기 스케일 (F/D² ∝ D^−1) ↔ 평판 pristine (≈무관) 의 차이를 넓은 AM 입도에서 먼저 점검 ④ 실험 압밀체의 AM 파괴 분율과 견줄 때 시료 회수 경로를 적는다 (코인셀 분해가 입자를 깬다 · SI §6).

**[StallardJES22]** `papers/stallard2022_nmc811_single_crystal_shear_strength_lithiation.md` — **J. C. Stallard, S. Vema, D. S. Hall, A. R. Dennis, M. E. Penrod, C. P. Grey, V. S. Deshpande, N. A. Fleck (Cambridge · Faraday Institution), *J. Electrochem. Soc.* 169, 040511 (2022)**
(2026-11-12 추가 · 후보 표 N-12 · [Wheat23] 의 [32] · [Sharma23] 의 [12] 원문 · [Stallard22] (같은 제1 저자의 *Joule* 리뷰) 와 다른 논문).  ★★ 정본에 처음 들어온 **단결정 NMC811 의 역학 값** — [Stallard22] 표의 '단결정 NMC: 없음' 자리 · 입자 **안 슬립** 층 (2차입자 통째 분할 [Wheat23] · [Dang19] 과 다른 층).
- **무엇을 쟀나**: Li-Fun 단결정 NMC811 (대부분 1–3 µm · 판상) 테이프 캐스팅 **무압연** 양극 (NMC 54 · 결합제 7 · 기공 39 vol% · 65 µm) 을 경도 H 50.4–946 MPa 금속 기판 9 종 (SI 표 S1) 위에 놓고 Vickers 로 층 두께의 3.0–3.5 배까지 눌러 (2 µm s⁻¹ · Ar 글러브박스) 층 평균 견인력 = H → **뺀 뒤** SEM (×10⁴) 으로 슬립 띠 · 균열 입자 분율 F(H) · y = 1 · 0.58 · 0.14 (액체 전지 C/20 충전) · 조건마다 압흔 1 개 · 4 장 × ≈100 입자.
- **수치**: H₀ = 93 · 51 · 42 MPa · α = 20 · F₀ 0.12 (본문) → Reuss σ = H/(1 − 0.46) + 기저면 τ = σ sin2φ/2 → **τ_C 86 ± 12 · ≈47 (Fig. 7c 만) · 39 ± 5 MPa** · F (y = 1) 0.13 → 0.55 (283) → 0.87 (796 MPa) · 균열 분율 0.01 → 0.63 (946 MPa) [판독 · 벡터].
- **2 차 인용 대조**: [Wheat23] L196 (전단강도 감소 · 서지) ✓ · [Sharma23] L191 *"(값 없음) … 캘린더링 슬립/전단띠"* — 원문 = 무압연 층 · *"slip bands"* (14 회 · "shear band" 0 회) · 캘린더링은 초록 · 결론의 함의뿐 · 값 있음 → 카드 문제로 보고 (고치지 않음).
- **우리 AM 가정에 대면** (판정 아님 · 숫자만): 가장 유리한 방위 일축 개시 2τ_C = 172 · 94 · 78 MPa (f 0.46) · 93 · 51 · 42 (f 0) [카드 산술] ↔ 우리 300 MPa 끝 AM 평균 축응력 어림 ≈ 325–385 MPa (f_AM 0.675–0.794 · φ_AM ≈ 0.62 [우리 산술]) — 다이 안은 옆 압축이 있어 슬립을 미는 것은 편차 응력 → 축응력 비로 판정하지 않는다 · 우리 MPM SE 문턱 (일축 0.318 GPa · 보정값) 보다 AM 단결정의 가장 유리한 방위 슬립 개시가 낮다 (양 · 재료 다름).
- **⚠ 통제 경고**: 액체계 LIB 다공 층 (SE 없음 · 결합제) · Reuss + f 0.46 (누른 채 CT 두께 38–49 µm ← 65 µm [판독] = 거의 치밀 → τ_C 범위 [46.5, 86] MPa [카드 산술] · 저자도 상한) · 뺀 뒤 표면 세기 · H₀ 의 위치는 아래쪽 시험점 0 · 50.4 · 127 MPa 와 맞춤 모양이 정함 (y 0.58 ↔ 0.14 막대 겹침) · 방위 p(φ) 대칭 가정 · 원문 안 어긋남 (12 ↔ 120 N · p(π/4) 식 ↔ 그림) · 온도 · 슬립 방향 [미확인].
- **판정 · 행동 (비준 대기, 이 항목이 코드를 바꾸지 않는다)**: ① 원고 · SI 의 AM 가정 문장에 이 논문을 한정어 인용처로 ② real_14 AM_S 입자별 Love–Weber 편차 응력 분포 ↔ τ_C 범위 — 결과 전에 판정 문장 등록 (방위 무시 = 상한 · 등방 가중 두 꼴) · AM_P 다결정에는 쓰지 않음 ③ σ_y,AM = H/3 (`analyze_tabor_regime.py:79-81`) 에 '층상 결정은 슬립계 < 5 — H/3 ≠ 일축 항복' 한정어 ④ A10 사이클 원장: 단결정 슬립 문턱의 상태 의존 (86 → 39–47 MPa) — y 칸 필수.

**[Heenan20]** `papers/heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct.md` — **T. M. M. Heenan, A. Wade, C. Tan, J. E. Parker, D. Matras, A. S. Leach, J. B. Robinson, A. Llewellyn, A. Dimitrijevic, R. Jervis, P. D. Quinn, D. J. L. Brett, P. R. Shearing\* (UCL · Faraday Institution · Diamond), *Adv. Energy Mater.* 10, 2002655 (2020)**
(2026-11-12 추가 · 후보 표 N-20 · [Wheat23] 의 [17] · [Stallard22] 의 [121] · [StallardJES22] 의 [5] 원문).  ★★ 정본에 처음 들어온 **NMC811 2차입자 안 1차입자 사이 공극의 1 차 값** (32 nm 나노 CT) — 액체계 LIB 시트 · 실험 영상만.
- **무엇을 쟀나**: NEI 제 NMC811 시트 (Material 1) 의 같은 크기 (≈16–18 µm) 2차입자 두 개 — 사이클 없음 ↔ 흑연 상대 4.5 V 5 사이클 → 3.0 V — 를 Zeiss 810 Ultra 32 nm 복셀로 · NLM 필터 + top-hat 분할 · 1차입자 분할 (붙은 둘은 하나로 셈).
- **수치 (그림에만 · 본문 숫자 없음)**: 1차입자 사이 공극 **13.5 → 19.6 %** (Fig. 7d [판독] · 오차 막대 = 깊이별 최소 · 최대 13.1–14.7 · 17.9–22.9) · 깊이별 사이클 없음 13.2–14.5 % (평탄) ↔ 사이클 뒤 17.7 → 22.7 % (중심 쪽 증가) · 표면 통로 ≈2 → 최대 8 µm · 큰 기공 ≈500–900 nm · 측정 가능 1차입자 평균 **≈1 µm → 600 nm** (p.9 인쇄 · 붙어 있던 1차입자의 분리).
- **2 차 인용 대조**: [Stallard22] *"porosity of a LixNi0.8Mn0.1Co0.1O2 secondary particle increased from 0.14 to 0.19 over 5 cycles"* — 숫자는 그림과 대체로 같다 (0.19 ↔ 판독 0.196) · 원문은 **서로 다른 두 입자** (*"These are different particles"* p.9 · n = 1 + 1) 비교라 '한 입자가 늘었다' 가 아니다 · 저자 경고: 나노입자가 공극처럼 보여 공극 분율이 커질 수 있다 (p.11).
- **우리 AM 가정에 대면** (판정 아님): 우리 AM = 치밀 탄성 구 (E 140 GPa · 내부 공극 0) ↔ 실측 2차입자 ≈13.5 % 다공 · 실험 기공률이 결정 진밀도 기준이면 ε_sphere 와의 차 ≈ φ_AM × 0.135 (φ 0.5–0.7 → 6.8–9.5 %p [카드 산술 · 가정]) — `stallard2022_cathode_…` §9-5 의 질문에 처음 생긴 1 차 수 · 순수 SE 랩 기준 (10–13 % · 1.64 g/cm³) 과는 무관.
- **⚠ 통제 경고**: n = 1 입자씩 · 32 nm (더 작은 공극 놓침 ↔ 나노입자로 과대) · 캘린더링된 시트의 입자 ('Raw' = 원분말 아님) · 공급사 NEI · 액체계 · 역학 값 0 (E · H · K_IC · 강도 · 압력 없음).
- **판정 · 행동 (비준 대기, 이 항목이 코드를 바꾸지 않는다)**: ① 복합 양극 기공률을 실험과 견주는 표에 '실험 밀도 기준 · AM 내부 공극 몫' 한 줄 (단계 0 · 결과 전 등록) ② 원고 · SI 의 'AM 치밀 구' 가정에 이 값을 한정어 (n 1 · 32 nm · 시트 입자) 와 함께 한계로 ③ 원분말의 공극 · 결함 = [18] Heenan *Adv. Sci.* 7, 2000362 (2020) — 카드 없음 · 확보 1 순위.

---

> 2026-10-13 추가 — `kim2012_lno_lco_surface_energy_morphology_dft` — 같은 800/900 °C 소성에서 1차입자 최빈 LiNiO₂ ≈1.8/2.2 µm vs LiCoO₂ ≈4.2/5.6 µm · Co 10 % ≈4.0 · Mn 10 % ≈1.8 µm [SI 판독] — 저자 해석 = 낮은 표면 에너지가 Ni-rich 의 작은 1차입자 · 다결정 응집을 만든다 → AM_S/AM_P 구분이 Ni 함량과 엮인 배경 (입력값 아님 · 양이온 혼합 정량 없음 · 조성 4 개).

## H. 혼합 공정 축 — **우리에게 통째로 없는 단계** (2026-09-20 신설, 9 편)

> **왜 절을 새로 여나.** §A–§G 는 전부 **압밀 뒤**의 침대를 다룬다. 아래 아홉 편은 그 **앞 단계**,
> 즉 분말이 믹서를 거치는 동안 일어나는 일(분쇄·편석·turnover·건조)을 다룬다.
> 우리 파이프라인에는 혼합 공정 축이 **없다** — 초기 침대를 무작위 비중첩 삽입으로 만든다.
> 그러니 이 아홉은 **대조군이 아니라 빈칸의 지도**다.
> ⚠ 예외 하나 — **H-6 Otani 만 우리 계(LPSCl + 압축)에 직접 닿는다.** 나머지는 공정·소재가 다르다.
>
> ⛔⛔ **이 절 전체에 걸리는 전제 하나** — `litdb/our_dem_baseline.md` 는 **값이 0 개인 자리표시**다
> (DEM/MPM 기준값 문서가 이 브랜치에 없다). 따라서 아래 항목들은 **수치 대조를 닫지 못한다.**
> 할 수 있는 것은 ① 논문이 무엇을 주는지 ② **우리 어느 축에 닿는지(이름으로)** ③ 인용 금지선이고,
> *"문헌 X vs 우리 Y"* 형태의 숫자 비교는 기준값이 정본으로 승격된 뒤에 쓴다.
> ⚠ 아래는 **digest 본문에서 쌓았다.** 각 digest 의 figures 크로핑은 이번에 **보지 않았다** —
> 그림에서만 읽히는 값은 인용하지 않았고, 필요해지면 `litdb/figures/<slug>/` 를 먼저 본다.

### H-1. `asylbekov2023_cb_fragmentation_pbe_dem_dry_mixing` — 우리에게 없는 능력 하나를 아주 싸게 푼다

> **무엇을 주나.** 건식 고강도 혼합 중 **카본블랙 응집체의 분쇄**를 모델링한다. 방법이 우리 것과
> 구조적으로 같은 회피다 — **CB 를 DEM 에서 통째로 뺀다.** DEM(Rocky · coarse-grain 100 ·
> Hertz–Mindlin + JKR)에는 **NCM622 만** 들어가고 그것이 분쇄 매체 역할을 한다. DEM 은 두 통계
> (평균 주응력의 질량가중 분포 · 입자정규화 접촉빈도)만 **5760 셀 오일러 격자**에서 뽑아
> **population balance equation** 에 넘기고, CB 는 *size space* 에서 따로 산다.
>
> **★ 우리 축에 닿는 곳.** ⛔ **첨가제 입도 진화(분쇄·재응집)** — 우리에게 **통째로 없는 축**이다.
> 이 논문이 그 빈칸의 완성된 템플릿(PBE: birth/death + MOC + Kumar + RK4 + Nelder–Mead)을 준다.
> ODE 수준 비용이라 **GPU 도 필요 없다.** 우리는 복셀 격자가 이미 실공간이므로, 도입하면
> **local PBE**(복셀별)로 갈 수 있어 그들 0D 보다 앞선다. ⚠ 파라미터는 **전면 재보정** 필요.
>
> **★ `SP_D = 0.20 µm` 에 출처가 붙는다.** 건식(본 논문) · 습식[63] · 마이크로DEM[64] **세 경로가
> 같은 0.2 µm 분쇄 하한**을 준다 ⇒ 우리 Super P blob 크기는 임의가 아니라 **"완전 분산 극한"** 이다.
> ⚠ grade 가 Super C65 로 다르고 **하한 ≠ 평균**임을 같이 적는다.
>
> **⛔ 인용 금지 (digest §10 에서 승계)**
> · **응력 절대값 전이 전면 금지** — 믹서 10²–2×10⁵ Pa vs 우리 300 MPa, **3–6 자릿수** 차.
>   그대로 넣으면 모든 CB 가 첫 접촉에서 하한까지 분쇄되는 무의미한 답이 나온다.
> · *"CB 응집체의 파괴강도는 X Pa"* — σ_crit 은 독립 측정이 없고 λ 와 축퇴이며 **hold-out 실패**다.
> · **VGCF·PTFE 에 적용 금지** — 섬유는 굽힘·좌굴, PTFE 는 연신·피브릴화다. 이 breakage 물리는
>   **CB 계열(우리 Super P)에만** 논의 대상이다.
> · **바인더가 들어가는 우리 건식 공정에는 그대로 부적합** — 저자 스스로 *"바인더를 넣으면
>   재응집 모델링이 필수"* 라 적는다. 이 모델에 재응집이 없다.
> · **재현 불가** — 입자수·Δt·PBE 클래스 수·λ 전부 미보고, *"Research data are not shared."*

### H-2. `chibwe2020_nnsi_segregation_index` — 지표를 바꾸라는 근거가 **아니다**

> **무엇을 주나.** 최근접이웃 기반 편석 지표 **NNSI** — 동종 최근접 **거리**로 분리의 **스케일**을 잰다.
> 좌표만 있으면 되고 접촉 판정이 불요하며, **상별로 완전히 분리**된다(`SI_A`,`SI_B`,`SI_C`).
>
> **★ 우리 축에 닿는 곳.** `prereg_m7` 의 주지표 `E_XY`(접촉 enrichment)와 **다른 축**이다 —
> 포함관계가 없다. NNSI 의 고유 가치는 접촉이 못 보는 *"닿진 않았는데 뭉쳐 있다"* 를 보는 것이고,
> 그 축은 **압밀 전 loose 프레임**에서 산다.
>
> **⛔ 주지표를 바꾸지 않는다.** 이유는 지표 우열 이전에 **규율**이다 —
> `prereg_m7_aggregation_20260919.md` 가 **런 전에** 주지표·판정선·보고창을 봉인했다.
> 문헌 카드를 읽고 주지표를 갈아끼우면 그 순간 사전등록이 아니다. 교체가 필요하면 **다음 런의
> 새 사전등록**으로 한다. 지표 자체로 따져도 `E_XY` 가 우리 조건에 가장 맞다 — 무작위 null 을 갖고,
> 압밀 후 프레임에서 살아 있고, 겹침·팽창에 둔감하다. **NNSI 에는 무작위 null 이 아예 없다**
> (`SI = 1` 은 *격자형 균일*이지 무작위가 아니다).
>
> **역할 배치 (권고)** — 주 `E_XY`(압밀 후, **판정**) · 부1 GNN형 입자별 커널(같은 프레임, 공간 지도) ·
> 부2 NNSI → `l̄_A/d_A`(**침강 종료·압밀 전**, 서술 전용, porosity 병기).
>
> **⛔ 인용 금지**
> · *"두 지표가 서로를 검증했다"* — 다른 양이라 일치는 우연한 공행이고 불일치는 결함이 아니다.
> · **문헌이 우리 계를 검증했다고 쓰기** — 이 논문과 GNN 카드 둘 다 **3성분 이상 0 건**,
>   크기비 시험이 0.5(우리는 **1/12 = 0.083**), **압밀 공정 없음**. 어느 쪽도 우리 계 근처에 못 온다.
> · **주기경계 처리 없이 우리 침대에 붙이기** — minimum-image 를 안 넣으면 경계 입자의 `l̄` 가 과대평가된다
>   (논문도 이 처리를 언급하지 않는다).
> · `SI` 숫자만 적기 — `porosity`·`⟨δ⟩`·`f_A`·`n_A` 를 **반드시 같이** 보고한다.

### H-3. `hare2026_dem_pept_dry_mixing_nmc622_eirich` — 연화 정당화의 **검증된 선례**, 그러나 배수는 안 옮긴다

> **무엇을 주나.** 산업 Eirich 믹서의 건식 혼합을 DEM 으로 돌리고 **PEPT(양전자방출 입자추적)로
> 속도장을 실험 검증**한다. 우리 축에서 드문 것 — *보정형 DEM 의 유동장이 실측과 맞는지*를 실제로 본다.
>
> **★ 우리 축에 닿는 곳 둘.**
> ① **frame[2] 연화 정당화.** *"coarse-grained/보정형 DEM 에서 강성·마찰·표면에너지를 실측 분체거동에
> 맞춘 유효값으로 쓰는 것은 확립된 관행"* 이라는 문장에 **실험 검증이 달린 선례**가 생겼다.
> ⚠ 반드시 같이 적을 것: **"배수는 전이되지 않는다 — 그들 ≈650×, 우리 18× 는 체제가 다르다."**
> (그리고 그 ≈650× 자체가 **digest 산술**이지 논문 주장이 아니다.)
> ② **초기 패킹의 약한 방어.** 산업 믹서에서 NMC turnover 가 **~15 s 에 포화**(산업 혼합 2–5 min)
> ⇒ *"혼합 후 분말은 turnover 관점에서 포화이므로 균질 랜덤 초기구조는 과한 가정이 아니다."*
> ⚠ **약한** 이유 — 그 지수는 **동일 물질 자기혼합**이라 **SE↔AM 이종 분산의 균질성은 여전히 미검증**이다.
> 이 한정어를 문장에서 빼면 안 된다.
>
> **★ 바로 차용 가능한 진단 포맷.** *"여러 평균창을 겹쳐 시간수렴을 보이는"* 그림(Fig 11d/12d)은
> 우리 MPM 정상상태·DEM 정착 판정에 그대로 이식된다. ⚠ 우리 교훈과 합치면 **"세 창이 겹친다"는
> 수렴의 필요조건이지 충분조건이 아니다** — 속도 사다리가 필요하다. 본 논문은 그 한계를 안 짚는다.
>
> **⛔ 인용 금지**
> · **σ·porosity 가 0 개다** — 이 카드로 전달·압밀 주장을 만들 수 없다.
> · **NMC622 단상**(SE·CB·바인더 **의도적 제외**) ⇒ 상별 거동이 존재하지 않는다. 절대값 전이 전면 금지.
> · `γ_pp 0.25 J m⁻²` → 우리 `adhesionStiffness` 환산 금지 · **Lacey k** 우리 시간상수와 비교 금지 ·
>   **granular temperature** 우리 요동 지표와 비교 금지 · **Pe 절대값** 인용 금지(값이 단조롭지 않다).
> · *"혼합이 15 s 면 끝난다"* 를 *"SE 분산이 15 s 면 끝난다"* 로 읽지 말 것.
> · ★ **검증강도와 서사가 반대 방향이다** — 30 m/s 에서 일치가 가장 나쁜데(저자도 "이유 불분명")
>   핵심 결론(자유표면 이탈·granular gas)이 바로 거기서 나온다. **이 카드의 가장 중요한 경계선.**
> · **식을 그대로 옮겨 구현하지 말 것** — 인쇄 오류 3 건(eq 6 `G*` 분모 `E₂` 중복 · eq 7 JKR γ 누락 ·
>   eq 11 granular temperature `1/N` 누락).

### H-4. `jadidi2023_dem_batch_solid_mixers_review` — **계보와 포지셔닝**만 가져온다 (값은 0 개)

> **무엇을 주나.** 배치식 고체 믹서 DEM 리뷰. **재료 수치가 0 개**인 대신 **분류·계보·분야 통계**를 준다.
>
> **★ 우리 축에 닿는 곳 셋.**
> ① **`E_XY` 에 계보가 붙는다.** 분야 분류상 **contact-based mixing index**(Bhalode & Ierapetritou 2020 의
> 3 계열 중 하나)이고 재료가 **Stambaugh 2004 의 SI** 와 같다. 원고 문장으로 바로 쓸 수 있다.
> ⚠ **SI 자체를 우리 값으로 계산하지 말 것** — 범위 `2–0` 규약과 정규화가 달라 `E_XY` 와 직접 비교되지 않는다.
> **계보만** 인용한다.
> ② **분리 기전에 문헌 이름표.** *"믹서 없는 정착·압밀에서도 **percolation**(크기)과 **push-away**(밀도)는
> 유체 없이 작동한다 — trajectory·elutriation 만 유체를 요구한다"*(Rhodes 2008, via 이 리뷰 §2.2).
> *"우리 계에 분리 물리가 있다"* 를 문헌 정의로 정당화하는 가장 짧은 경로.
> ③ **포지셔닝 한 문장.** DEM 혼합 연구는 **80 % 구형 · 82 % 비점착 · 46 % 단분산**(Fig 4) ⇒
> 삼성분·크기차·점착 침대(우리)는 리뷰 자신이 *산업과 학계의 간극*이라 부르는 **16 %/18 % 코너**다.
>
> **★ 지금 있는 덤프로 잴 수 있는 것.** `D_ij`·`Pe`·granular temperature 는 변위·속도 시계열만 요구하고
> 우리 압밀 런 atom 덤프에 이미 있다 ⇒ **재배열을 처음으로 관측량으로 만드는 경로.**
> ⚠ 연화(frame[2])와의 연결 주장은 **런 전 등록 없이는 금지** — 지금 말할 수 있는 것은 *"측정 가능하다"* 까지.
>
> **⛔ 인용 금지**
> · **재료 수치 0** — σ·E·porosity·점착 에너지의 절대값을 이 리뷰에서 가져올 수 없다.
> · *"Jadidi 리뷰가 X 지수를 권고한다"* — **지수의 장단점 평가가 리뷰에 없다**(§4.7.3).
> · **격자/표본크기 의존·크기차 편향 경고를 이 리뷰 인용으로 달면 날조다**(§4.7.4–5 에 그 서술이 없다).
> · *"리뷰가 coarse-graining 을 검증했다"* — 허용조건·실패모드가 없다(§4.5).
> · **표의 귀속을 그대로 인용하지 말 것** — 리뷰 내부 불일치 실측 2 건(`PSMI`↔`PMSI` · Halidan 2014 를
>   Table 5 는 ribbon blender, Table 10 은 bladed mixer 로 싣는다). 원저로 확인한다.
> · ⚠ **원저들의 결론이 서로 충돌하는데 리뷰가 조정하지 않는다** — 다분산이 분리를 늘린다(Alchikh-Sulaiman)
>   ↔ 줄인다(Remy 2011) 등 3 쌍. 한쪽만 떼어 인용하면 안 된다.
>
> **★ 점착 앵커에 대한 정직한 한정.** 리뷰는 보정(AOR/shear cell)을 *"현실적 결과의 열쇠"* 라 부르고
> 우리 `m7` A/B/C 에는 그 앵커가 **0** 이다. 다만 리뷰 안의 **Pantaleev 2017** 이 그 앵커를 붙이고도
> *"혼합속도를 **정성적으로만** 예측"* 했다 ⇒ AOR 앵커의 값어치는 *"절대 예측"* 이 아니라
> *"우리 `k_c` 가 실물 분말의 어느 밴드에 있는지"* 까지다. 이것은 `prereg_m7` 의 **상대-비교 설계를
> 약화시키지 않고 오히려 그 설계가 옳았다는 근거**다.

### H-5. `lippke2023_dem_drying_structure_formation_lib` — ⛔ **습식이다.** 건식 앵커로 섞여 들어가는 것이 실제 위험

> **먼저 "안 쓴다"를 확정한다.** 건조 물리(모세관·부력·항력·윤활)와 그 결과 수치는 우리 건식 공정에
> **전이하지 않는다.** 제목에 '전극 구조형성'만 있고 '습식'이 없어서, *"DEM 으로 전극 구조를 만든 선례"*
> 를 모을 때 **건식 앵커로 잘못 섞여 들어가는 것**이 이 카드의 가장 큰 위험이다.
>
> **★ 그래도 우리 축에 닿는 것 셋 — 전부 *방법론*이지 값이 아니다.**
> ① **첨가제 표현부피 규약.** 우리 SDCP/VGCF 표현부피 논쟁에 *"DEM 구 표현에서도 같은 문제가 있고,
> 그쪽은 **보정**으로 풀었으며 우리는 **참부피 앵커**로 풀었다"* 는 비교 서술을 넣을 수 있다 —
> 우리 규약의 **상대적 강함**을 보이는 배치.
> ② **pore chord-length 분포를 새 검증축으로.** 우리 복셀 침대에서 chord-length 분포를 뽑아
> Hg-intrusion 과 대조하면 **porosity 는 맞는데 공극 크기 분포가 틀린** 경우를 잡을 수 있다.
> **본 논문이 바로 그런 경우다** — 거시 밀도를 맞춘 구 모델이 피크 위치를 0.8 µm 낮게, 폭을 좁게,
> 수백 nm 소공을 전무하게 낸다. ⇒ *"거시 밀도를 맞췄다"가 "미세구조를 맞췄다"는 뜻이 아니다.*
> 우리 전달 계산이 공극 크기에 민감한 경우(τ·Knudsen·계면면적) 그대로 적용된다.
> ③ **반면교사 — 검증량의 독립성을 먼저 세어라.** Fig 6 은 두께와 밀도를 두 축으로 그리지만
> 본문이 *"porosity 와 density 는 두께에서 직접 계산된다"* 고 적는다 ⇒ **한 수**다. loading 4 점 중
> 1 점은 보정점이라 **진짜 예측은 3 점**이고, 분포 검증 1 개(pore size)는 **안 맞는다**.
> ★ 우리도 같은 실수를 했다(2026-09-09 CDX-16: scaffold 런의 porosity·thickness·coverage 가 독립
> 3 중 교차검증이 아니라 같은 기하를 공유). **"그림이 두 개라고 검증이 두 개가 아니다"** 를
> 우리 리뷰 체크리스트에 넣을 문헌 사례가 하나 더 생겼다.
>
> **⛔ 인용 금지**
> · **건조 물리·모세관 수치 전량** — 우리 건식 공정에 비적용.
> · **보정 파라미터 (μ, ε_CB) 를 물성으로 인용 금지** — 시간압축이 힘의 비를 보존하지 않는다
>   (모세관/중력 ≈1/110 · 모세관/vdW ≈1/1100 로 줄어든다). 저자 스스로 *"물리적 정확성의 손실"* 을 인정한다.
> · ★ **보정이 축퇴다** — 저자가 *"마찰계수와 CB porosity 가 둘 다 클수록 두께가 커진다"* 고 적는다.
>   관측량은 두께 **1 개**뿐이라 `(μ, ε_CB)` 의 해가 유일하지 않고, 다른 조합은 **pore 구조를 다르게** 낸다
>   — 그리고 실제로 pore 분포가 틀렸다. 축퇴를 깨려면 두 번째 독립 관측량이 필요한데 논문은 하지 않았다.
> · **두 porosity 를 관례 통일 없이 비교 금지** — 실험은 PVDF 를 고체로 치는데 **DEM 에는 PVDF 고체상이 없다**
>   (derived: 실험 관례 ≈43 % vs DEM 부기 ≈45 %). 논문은 이 차이를 논하지 않는다.
>   **우리 `ε_sphere` vs `ε_union` 논의와 같은 부류다.**
> · **vdW 배제 논증을 황화물 슬러리로 옮기지 말 것** — NCM/PVDF/NMP **이 조성 전용**이라고 저자가 경고한다.
> · **재현 정보 부족** — DEM 코드명·timestep·입자수·ν·COR·rolling friction·vdW 컷오프 전부 없다.
>   차용하려면 그 공백을 **우리가 메워야 하고, 그 메움은 우리 선택이지 논문의 값이 아니다.**
### H-6. `otani2025_dem_se_dispersion_aggregation_compression` — ★ 이 절에서 **우리 계에 가장 가까운 논문**

> **무엇을 주나.** LPSCl SE 의 **응집 상태**를 초기조건으로 심고 0→1000 MPa 로 가압한다.
> 공정 모사 없이 **결과물(응집체)만** 심는 설계 — 우리에게 없는 혼합 축을 *우회*하는 방법이다.
> SE 가 **우리와 같은 LPSCl** 이고 `E 22.1 GPa` 가 **우리 DFT `E_VRH 22.06` 과 −0.2 %** 로 맞는다.
> porosity 관례도 **Σ구부피/박스 = 우리 `ε_sphere` 와 같은 계열**이다 — 드물게 관례가 맞는 문헌이다.
>
> **★ 우리 축에 닿는 곳 셋.**
> ① **"응집수 스윕" 설계도.** 우리 스택에서 씨앗 배치형(SE 삽입 시 클러스터 중심좌표를 미리 생성해
> 심는다)이면 **코드 변경이 거의 없다.** 결속은 이미 있는 `m7` SE–SE 점착(AM–AM 의 10 배)이 일부 해 준다.
> ★ **우리 덱은 이미 "SE 가 끈끈한 상" 이라 적어 놓고 그것을 한 번도 *공정축으로* 써 본 적이 없다.**
> 총 SE 부피·1 차입경·조성 고정이 이 설계의 생명이다.
> ② **"실효 입자수" 분산지표를 우리가 먼저 구현한다** — 논문은 제안만 했다. SE 상 접촉/근접 그래프의
> **연결성분 개수**가 곧 그것이고, 우리는 이미 그 기계를 갖고 있다(`network_conductivity.py`).
> ⇒ `n_SE_clusters` · `N_eff` · 클러스터 크기분포를 **σ_ionic 폼의 CN·cov·f_p 와 회귀**.
> ③ **응집수 ↔ 실효 입경비 사상.** `d_eff = d_SE·N^(1/3)` 로 보면 **우리 `r_SE` 0.5→1.5 µm 스윕이
> `N_agg ≈ 1→10` 구간과 같은 축**이다 ⇒ ★ **검정 가능한 예측**: 우리 σ_ionic 폼의 `r_SE` 의존과
> Otani 의 접촉면적 감소가 같은 방향·같은 크기인지 대조하라.
>
> **⛔ 인용 금지**
> · **AM 이 NCM111, E = 71 GPa** 로 우리 140 GPa 의 절반 ⇒ **힘사슬·하중분담·상대밀도 절대값 전이 금지.**
>   SE 는 같은데 **AM 이 다르다** — 절반만 같은 계다.
> · **전달물성이 하나도 없다** — *"밀도가 낮아 σ 가 낮을 것"* 은 정성 추론이다. σ 근거로 인용 금지.
> · ★ **100× 조대화가 점착에서 상사를 깬다** — JKR 무차원수가 100 배, Bond 수가 **10⁴ 배** 작아진다.
>   그들이 검증한 양(압축단계)은 **점착이 원래 무시가능한 곳**이고, **점착이 결정적인 단계
>   (중력충전 = 초기구조)는 검증되지 않았다.** 그런데 논문의 결론이 바로 *"초기구조가 전부를 결정한다"* 다
>   ⇒ **결론을 떠받치는 단계가 가장 취약하다.** 우리 함의: **조대화 DEM 에서 γ 를 그대로 들고 가면 안 된다.**
> · **소성이 전혀 없다** — 접촉 소성조차 없다. 300 MPa 에서 SE 접촉면 평균압이 이미 황화물 경도를 넘는데
>   모델은 탄성으로 민다 ⇒ **고압(≳400 MPa) 절대 밀도는 물리가 아니라 탄성 관입의 결과**로 읽는다.
> · **응집체 결속강도가 미보고 자유 파라미터**이고(본문과 `1000 GPa` 충돌), **입자수·seed 수도 미보고**다.
> · **단일 조성·단일 입경쌍·각 상 단분산** ⇒ **Furnas dip·패킹 최적점 논의에 쓸 수 없다.**

### H-7. `sun2026_dem_extrusion_recirculation_dry_electrode` — ⛔ **위상이 반대다.** 섬유 해상도 실패 사례로만 쓴다

> **무엇을 주나.** 트윈스크류 **용융 압출 + 재순환**(170 °C)으로 건식 전극 필라멘트를 만든다.
> LIGGGHTS 라 입력 관용구·STL 벽·덤프 구조가 **그대로 읽힌다**는 것이 실용적 이득이다.
>
> **⛔ 그러나 위상이 반대다.** 그들은 **공극 = 나중에 전해액이 채울 좋은 것**, 우리는 **공극 = 나쁜 것**
> (SE 고체망이 이온을 나른다). 그리고 **σ_e 의 담지상이 반대다** — 그들은 BC(바인더+탄소)가 전자망이고
> AM(LFP)은 절연이며, 우리는 AM(NMC)이 전자망이다. **그들 σ_e 결론을 우리 σ_e 논의에 직접 옮기면 안 된다.**
>
> **★ 우리 축에 닿는 곳 셋 — 전부 *반면교사*다.**
> ① ★★ **"섬유를 구의 유효물성으로 접으면 σ_e 의 *순위*를 잃는다" 의 제3자 실패 사례.**
> 그들은 CNF 를 Halpin–Tsai 로 E 에, 균질 10 S/m 로 σ 에 접었고, F1–F4 에 **같은 σ_BC** 를 주는 순간
> σ_e 열은 **porosity 의 재서술**이 되고 **실험 순위가 뒤집혔다.** 우리는 PTFE 피브릴을 복셀 격자에
> **실제 기하로 스탬프**한다 ⇒ `ptfe_stamp=off` 를 기각한 사전등록 논거에 외부 근거가 붙는다.
> ⚠ **"같은 결함" 이 아니라 "같은 부류(상 해상도 결손)의 반대 부호"** 로 적을 것 — 우리는 절연 피브릴을
> 차단체로 그리는 문제, 그들은 전도 섬유를 도체로 못 그리는 문제다.
> ② ★ **공정-속도 아티팩트의 크기를 재는 선례.** 회전수 2500→5000 rpm 이 porosity 를 **≈12 %p** 움직이는데
> 조성 전체 효과는 **5.8 %p** 다. 우리 플래튼 결함 트랙이 자기 계에서 *"정지 프레임이 porosity 를 정한다"* 고
> 발견한 것과 **정확히 같은 구조**다 — 우리는 진단하고 `--platen-mach` 로 봉인했고 그들은 진단하지 않았다.
> ③ **연화의 선례이되 정당화는 아니다.** 그들 `E ×1/1000` 은 **앵커 없는 선언**이고,
> 우리 18× 는 **실험 앵커 3 중**(Cronau overlap · MPM 독립 재현 · Heckel)이다.
> ⇒ **선례로 쓰되 정당화로 쓰지 말 것.**
>
> **⛔ 인용 금지**
> · ★ **논문 전체가 relative-only 라벨을 달고 있다** — 저자가 *"실험과의 직접 정량 비교는 infeasible"* 이라 적는다.
>   **절대값을 옮기면 그 라벨을 어기는 것이다.**
> · ★ **porosity 관례가 논문 안에서 통일되어 있지 않다** — 같은 런인데 Fig 5a ≈0.32 vs Fig 6a 0.266,
>   `D_eff/D₀ = ε/τ` 역산도 Fig 6 보다 **+0.05 높다**(두 오프셋이 일치). **관례를 명시하지 않으면 인용 불가.**
>   ⚠ 우리 `ε_sphere ↔ ε_union` 1.251 %p 오프셋 사건과 **같은 부류**다 — *"그들이 틀렸다"* 가 아니라
>   *"관례가 미기재"* 로 적는다.
> · **`D_eff` 단위 `m² s⁻¹` 가 물리적으로 성립하지 않고 정규화 기준이 없다** ⇒ 절대 인용 금지.
> · **σ_e 열은 독립 정보가 아니다** — σ_BC 가 동일하므로 σ_e 순위 = φ 순위의 역이다.
> · **배위수 19 / 127 은 접촉 배위수가 아니다**(컷오프 이웃 수, 정의 미기재). 우리 `Z` 와 나란히 적지 말 것.
> · **반복 0 · 오차막대 0** ⇒ 투입순서 결론(Δ 0.4–1.5 %)은 **보고 불가 등급**이다. 게다가 동시 투입이
>   porosity 는 더 높은데 σ_e 도 더 높아 **그들 자신의 기전과 부호가 반대**다.
> · *"압출 DEM 이 강체구 바닥 20 % 를 깼다"* 로 읽지 말 것 — 점착 + 겹침 허용 + q-보정 + 관례 미통일 때문이다.

### H-8. `lischka2025_dem_eirich_intensive_mixer_dry_mixing` — **"문헌 γ 에 접지한다" 는 계획을 좁히는 카드**

> **무엇을 주나.** Eirich 집약 믹서의 건식 혼합을 DEM 으로 돌리고 **토크·소비전력**으로 검증한다.
> 공정 기하·운전조건 8 축 스윕 + **코스그레이닝 상한 실측** + 에너지 회계가 체계적이다 —
> **우리에게 공정 축 자체가 없다**는 것을 가장 또렷하게 보여주는 카드.
>
> **★★ 가장 값진 것 — `m7` 의 "문헌 표면에너지 접지" 계획에 대한 경고.**
> 이 분야 문헌의 γ 는 **재료 물성이 아니라 그 CG 크기에서의 보정 상수**다. 저자가 직접
> *"NMC–NMC 표면에너지는 미지이고 측정하기 어렵다"* 며 실물 γ 를 쓰는 길을 포기한다.
> 같은 mm 급 CG 에서 **두 문헌 값이 67 배 차이**난다 (Lischka 0.3 J/m² @2 mm vs Frankenberg
> 0.0045 J/m² @0.5 mm; cohesion-number 로 0.5 mm 까지 내려도 여전히 **8.2 배** — 우리 산술).
> 실물 입경까지 밀면 **비물리적인 6e-5 J/m²** 가 나온다.
> ⇒ ★ **권고: `m7` 을 문헌 γ 에 접지하려는 시도는 하지 말거나, 한다면 반드시 "우리 입자 크기·우리 벌크
> 관측량에 우리가 보정한 값" 이라는 지위로만 할 것.** 이 논문은 그 지위 선언의 인용 가능한 선례다.
>
> **★ 우리 한계의 크기를 재는 눈금.** 실제 Eirich 믹서의 전단율은 최대 **10 s⁻¹**, 충돌속도 최대 **~33 m/s**,
> 그리고 **혼합 균질화는 20–30 초에 포화**한다.
> ⇒ ★ **우리가 정직하게 말할 수 있는 문장**: *"우리 모델은 혼합이 이미 완료된(RSD 포화) 분말에서
> 출발한다 — 그것은 이 공정계에서 30 초면 도달하는 상태이므로 합리적 초기조건이다. 우리가 표현하지
> 않는 것은 **균질화가 아니라 도전제 해쇄와 그에 따른 분말 상태 변화**다."*
>
> **★ 방법론 하나 — "노브를 바꿨을 때 어느 채널이 움직이나" 로 기전을 가른다.** 저자는 전단율 분포와
> 충돌속도 분포를 각각 뽑아, 전단은 툴속도에 거의 안 움직이고 충돌은 크게 움직이는 것으로 판정했다.
> 우리 `CL-44`/`CL-45` 와 **같은 형태의 논증**이고, `m7` 에서 *"비대칭이 응집을 만든다"* 를 주장할 때
> 경쟁 채널(크기차로 인한 접촉통계 편향)을 같은 방식으로 따로 재서 갈라야 한다는 모범 사례다.
>
> **⛔ 인용 금지**
> · ★★ **RSD 하한의 단위 혼동 — 논문의 결론문이 성립하지 않는다.** `RSD_s = 0.000625` 는 **분산**이고
>   같은 척도의 RSD 는 **0.05** 다 ⇒ *"RSD < 0.05, which is well above statistical random mixing"* 는
>   틀렸다. 같은 척도로 맞추면 **그들 결과는 무작위혼합 한계 위가 아니라 그 자리**다.
>   **인용할 때 이 정정을 반드시 붙인다.** (결론 자체에는 영향이 없고 오히려 회전용기 케이스를 더 좋게 만든다.)
> · **SE 가 없는 LIB 계**다. γ 0.3 J/m² · μ_s 1.0 · d 2 mm 전부 **2 mm CG NMC/CB 입자**의 값 ⇒
>   우리 LPSCl·µm 급 계로 **어떤 숫자도 옮기지 말 것.**
> · **Fig 6 검증은 반쯤 순환적이다** — 저자가 *"파라미터를 **조정해서** 파워 감소가 재현되도록 했다"* 고 적는다.
>   ⇒ *"모델이 파워 감소를 예측했다"* 가 아니라 *"측정된 분말 상태를 넣으면 파워가 맞는다"* 로 읽는다.
> · *"DEM 이 카본블랙 분쇄를 예측했다"* — **입자는 깨지지 않는다.** 예측된 것은 **분쇄에 쓸 수 있는 에너지**
>   (상한 프록시)이고, 그것을 분쇄량으로 바꾸는 다리는 **실험 곡선**이다.
> · **G = 1e8 Pa 는 계산비용 때문에 낮춘 값**(저자 명시) · **COR = 0.5 는 측정 불가라서 가정한 값**이고
>   충돌에너지에 `(1−k²)` 로 직접 들어간다 ⇒ **E_coll 절대값 전부가 그 가정에 걸려 있다.** 민감도 스윕 없음.
> · **CGF 판정이 γ 와 교락**돼 있다(γ 를 함께 재계산한 상태) ⇒ 기하 수렴과 점착 스케일링을 분리 못 한다.

### H-9. `nadeem2023_gnn_mixing_index` — ★★ **우리 `E_XY` 가 이 지표를 *포함한다*** (항등식)

> **무엇을 주나.** 이웃 그래프 기반 혼합지수 **GNN** — 이웃 중 타상 비율을 **조성이 정하는 무작위 기대로
> 나눈다**. 우리가 아는 한 이 계열에서 **무작위 null 을 가진 유일한 지표**다(NNSI 에는 없다, §H-2).
>
> **★★ 항등식 (우리 유도).** `f_i` 를 입자수 분율이라 하면
> **`M_GNN = Σ_i f_i · E_i`** 이고, 쌍으로 풀면 **`M_GNN = Σ_i Σ_{j≠i} [f_i f_j/(1−f_i)] · E_ij`** 다.
> 합성 계 5 종에서 `|M_GNN(Eq.20) − Σ f_i E_i| ≤ 7e-16` = **기계정밀도 일치**로 검증했다.
> ⇒ **우리 사전등록 주지표 `E_XY` 가 GNN 을 포함한다. GNN 을 따로 구현할 필요가 없다** —
> `E_ij` 를 재고 가중합을 하면 그것이 GNN 이다. **지표를 바꾸는 것이 아니라 보고 형식을 하나 더 얹는 것.**
>
> **★ 그리고 그 항등식이 곧바로 한계를 준다** (논문이 쓰지 않은 것): `M_GNN = 1` 은 *"모든 `E_i = 1`"* 을
> 뜻하지 않는다 — 가중평균이 1 이면 된다. ⇒ **한 상의 응집과 다른 상의 과분산이 서로 상쇄돼
> "완전혼합" 으로 읽힐 수 있다.**
>
> **⛔ 인용 금지**
> · ⛔ **"0 과 1 사이" 는 틀렸다.** 상계 `Σ_i N_i/(N_Total−N_i)` 는 이성분 50:50 에서 **2**,
>   논문 Case 2/3 에서 **2.80**, **우리 침대에서 71.86** 이다. 논문 주장은 **거의 등수비 조성에서만** 성립한다.
> · ⛔ **"M = 0 = 완전분리" 도 도달 불가**다 — 계면 입자는 언제나 타종 이웃을 갖는다. 같은 수직면 분리
>   초기조건이 Case 1/2/3 에서 **0.34 / 0.165 / 0.19** 로 읽힌다(2 배 산포) ⇒ **지표의 "0 점" 이 조성·크기에
>   따라 움직인다** ⇒ **케이스 간 절대값 비교 불가.** 논문은 그래도 세 Fig 을 나란히 놓는다.
> · ⛔ **"grid-independent" 는 절반만 참** — 표본 bin 은 없앴지만 **`n_nb` 라는 자유 노브가 그 자리를 차지**했고
>   감도를 재지 않았다. **우리 침대에서 12 배 이동**한다(0.018 → 0.221).
> · ⛔ **크기비 최대 1.33 → 우리 12:1 로의 전이는 외삽이 아니라 붕괴다.** 부분 배위수가 62 배 산포하는
>   계에서 **입자수-분율 무작위 기대가 성립하지 않는다.**
>   실측: 무편향이면 1.0 이어야 할 **무작위 배치** 침대에서 `M_GNN = 0.0239` = **42 배 과소**.
> · ⛔ **3 성분 식(Eq. 19/20)은 미검증**이다 — 전 실험이 이성분이고, **one-vs-rest 축퇴**가 있어
>   3 성분에서 정보를 원리적으로 잃는다.
> · ⛔ **이 논문에 DEM 이 없다** — *"DEM 데이터에도 쉽게 적용 가능"* 은 **전망 문장**이다.
>   **DEM 적용 선례로 인용하지 말 것.**
> · ⚠ **대조군 비교표를 이 논문에 귀속시키지 말 것** — 비교는 **Lacey 와 MGMMI 둘뿐**이다.
>   (이 digest 제작 중 실제로 다른 논문의 표가 섞여 들어왔다가 제거됐다.)
> · **frame[4] 위치**: 실험 앵커도 DEM 도 없으므로 **교차검증 상대가 아니다** — *"일치/불일치"* 를 말할 대상이 아니다.

> 2026-10-13 추가 — `lee2026_unveiling_ptfe_dry_electrode_digital_twin` — Fig. S7 혼합 시간 열 = PTFE 섬유가 LPSCl 을 NCM 옆에 가둬 부수고 문질러 코팅 형성 — 우리 믹서 DEM 에 없는 기전 (LC 팔의 코팅은 입력이지 결과가 아님).  2.5 µm 하위부피 SD 는 무작위 기준 없이 보고됨 → Lacey 정규화로만 비교.
> 2026-10-13 추가 — `lacey1954_particle_mixing_theory_index` — Lacey 원 정의는 s₀² = P(1−P) (표본 크기 무관) → 우리 판독기 (t₀ 실측 S₀²) 의 M < 0 과 시작상태 정규화의 처방 근거 · 덩어리형이면 1 − M ≈ n_g/n → 칸 사다리로 덩어리 크기 추정 가능 · 주판정 칸 n_eff ≈ 3.6–3.7 (작은 n 영역).
> 2026-10-13 추가 — `hersey1975_ordered_mixing_concept` — 논지 §2-5 '정렬 혼합' 원전 · 우리 조성 SE = AM 단층 수용량의 0.70–0.88 · s1 단독으로는 SE 껍질과 자유 덩어리를 못 가름.
> 2026-10-13 추가 — `pfeffer2001_dry_particle_coating_engineered_particulates` — 건식 코팅 = 정렬 혼합의 영구판 · 'interactive mix' = Orr (2차 귀속) · 1 µm 게스트 피복 11 % · 우리 드럼 (Fr ≈ 0.08) 은 코팅 장치 아님 → LC 코팅 = 입력 상태.
> 2026-10-13 추가 — `nase2001_granular_bond_collision_number_wet_cohesion` — 드럼에서는 Bo 가 아니라 충돌 수 Co 가 전이를 가름 · 우리 등록에 Co 없음 · 점착 계는 회전 ↑ 에 각 ↓.
> 2026-10-13 추가 — `chandratilleke2012_particle_scale_mixing_index` — 이론 분모 PSMI (M ≥ 0) · n = 7 무작위 기준은 1:9 크기비에서 붕괴.
> 2026-10-13 추가 — `jarray2019_cohesion_driven_mixing_segregation_drum` — 한 상만 점착 → 혼합 대신 분리 (논지 P1 방향의 실물) · 실측 F_AB 는 min · 기하평균 아닌 산술평균에 가까움.
> 2026-10-13 추가 — `alizadeh2018_dem_adhesion_calibration_segregation_heap` · `roessler2019_dem_cohesive_aor_cylinder_lift_calibration` · `geldart2006_powder_flowability_angle_of_repose_tester` — D3 앵커 절차 셋 (단일 성분 안식각 → JKR Γ / 원통 인양 상 전이로 SJKR CED / 소량 동적 안식각 + Hausner 비) · 점착 분말의 안식각 자체는 앵커로 부적합 (Roessler).
> 2026-10-13 추가 — `kim2024_optimal_cathode_composite_mechanical_mixing_se_coverage` — 믹서 논문 V1 (같은 총 SE 에서 코팅 상태) 의 "입히는 SE 몫" 2 수준 설계의 실험 선례 (부분 코팅 + 자유 SE 가 최적).
> 2026-10-13 추가 — `kawaguchi2023_doe_electrode_fabrication_dry_coated_ncm_lps` — 같은 Xs 비교인데 껍질 몫이 Xs 와 함께 53 → 14 % 로 움직이는 교락 설계 · 코팅 이점 180 MPa ×3.2–3.6 → 360 MPa ×1.09–1.21 [카드 산술] → 300 MPa 단일 수준이면 차이가 작게 나올 수 있다.
> 2026-10-13 추가 — `kawaguchi2017_dry_coating_parametric_na2so4_model_se` — 코팅 형태가 SE 비율에 걸린다 (V1 코팅 상태 · V3 SE 함량 교락) → 코팅 뒤 순조성 측정 필수 (게스트 30 wt% 투입 → 순 ≈20 wt%).
> 2026-10-13 추가 — `lee2024_shear_force_dry_process_cathode_coverage` — 건식이 2D 피복을 두 배로 올리지만 바인더 · SE 함량 · 성형이 함께 다른 결합 효과 (전단 단독 효과 아님).
> 2026-10-27 추가 — `wolf2026_extruder_vs_batch_mixing_core_shell_dry_sulfide_cathode` — ★ 같은 Picoline Nobilta MF (3000 rpm 45 min · 50 g · 총 7,140 kJ/kg) 가 8.7 µm NCM 은 입히고 3.8 µm 는 못 입힘 (운동에너지 ∝ D³ ≈12 배) = 우리 PC 9 · SC 4 µm 와 같은 크기비 ((9/4)³ ≈ 11.4) → V1 코팅 팔은 크기별 피복 확인 필수 · 총 비에너지 (SME) 는 지배 변수 아님 (껍질 모양은 ≈300 kJ/kg 압출 쪽) · 전력 ΔP/Δt (0.1 · 2.3 → 평탄 · 19.5 W/min) = 공정 중 상태 지표.
> 2026-11-12 추가 — `onoda1990_random_loose_packing_uniform_spheres_dilatancy_onset` — `alizadeh2018_dem_adhesion_calibration_segregation_heap` 가 무작위 기준 CoV_r 의 칸당 입자 수에 쓴 **충전율 0.6 의 뿌리**: 그 논문 참고 [49] (이 카드) 에서 0.60 은 Scott (1960) 의 값을 옮긴 것이고 (p.2727) 그 논문 자신의 값은 구속 중력 → 0 극한 0.555 ± 0.005 (균일 · 무점착 유리 구).  CoV_r ∝ 1/√(충전율) 이라 0.60 ↔ 0.555 차이는 CoV_r 4 % [카드 산술] — 우리 Lacey 판독기는 무작위 분산을 균일 삽입 런 실측으로 잡으므로 이 가정이 들어가지 않는다.
> 2026-11-16 추가 — `german2014_coordination_number_powder_densification` — §8-③ (압밀이 Z 를 바꾼다) 의 원전 [40] 확인: 평균 Z 는 상대밀도와 함께 오르고 (식 9 · 느슨 침대 f 0.55–0.64 에서 1 %p 당 0.12–0.14 [카드 산술]) 점착 · 마찰이 크면 밀도와 Z 가 **함께** 낮아진다 (*"Packing density decreases as adhesion or interparticle friction increase with a simultaneous decrease in coordination number"* p.369) — 그러나 **부분 Z_ij · 혼합 지표 영향은 원문에 없다** · E_XY (= n_XY ÷ n_XY^random · 무작위 기대 = N_contact f_X f_Y · 다른 종 쌍 × 2) 는 모든 접촉이 같은 배율로 늘면 상쇄되므로 팔 사이 차이는 상별 Z 의 **비균일** 변화에서만 생긴다 [카드 해석] → 보고창에 φ · 상별 Z_i 를 같이 적는 §8-③ 제안은 그대로 · 크기 판단은 상별 Z_i 실측으로.

### H-10. `johnson1971_jkr_surface_energy_contact_elastic_solids` — JKR 원전: γ = 두 표면 합 (= W) · SJKR CED ↔ W 대응식
> 떼는 힘 (3/2)πWR\* — 탄성률 무관 · 같은 물질이면 3πγ_sR\* (원문 p.304·306) ⇒ HB-02 "2 배 모호" 의 원전 쪽 닫힘 (EDEM/Hare 규약 [미확인]).
> CED = [9WE\*²/(4π²R\*)]^{1/3} [우리 산술] → LC 세 동종 쌍 W 6.27–6.30 µJ/m² (parcel) 로 같음 · 벽 규칙 = JKR 힘비 대비 SE 0.51 · AM_P 1.41 배.
> ⛔ 단단한 고체는 돌기 지배 (p.312) → 문턱 0.31 → 1 쪽 [추정] · 고무·젤라틴 값 이식 금지.

### H-11. `begat2004_cohesive_adhesive_balance_afm_colloid_probe` — 같은 탐침 CAB = 결합 규칙 없이 W 비 (논지 §2-8 판가름 측정의 원형)
> CAB_A × CAB_B = W_AA·W_BB/W_AB² — 9.06 · 0.050 ⇒ 기하평균 대비 W_AB 0.33 · 4.49 배 [우리 산술] · 덱 min 혼합쌍 규칙은 "접착 > 두 응집" 을 못 낸다.
> ⛔ Fig 8 인쇄 기울기 ≠ 그림·본문 · 35 % RH · 탐침 3 개.

### H-12. `deng2021_mechanical_surface_energy_tester_bond_number` — ⛔ "측정된 Bond 수" 는 감속도의 g 배수 — D3 앵커로 쓰지 않는다
> Table 2 Bo = 1 + a₅₀/g (15/15) · 창 ≈ 5.4–11.7 (Bo < 1 원리상 불가 — nase2001 의 Bo_g ≈ 1 문턱을 못 짚음) · 같은 논문 γ^d 로 JKR Bo 245–2.2×10⁶ · 기판 8 종 ≤ 2.5 % (W_AS↔W_SS 못 가름) · Fig 13 모형값 단위 10³ [우리 산술].
> 남는 것: FD-IGC γ^d 6 분말 42–58 mJ/m² · DEM 으로 흉내 낼 수 있는 낙하 탈착 형식 (곡선끼리 비교).

### H-13. `matsusaka2010_triboelectric_charging_powders_review` — 덱에 없는 힘 (마찰 대전): 원리 · 크기 · 측정
> CPD 구동 전자 이동 · q = q₀e^{−n/n₀} + q∞(1 − e^{−n/n₀}) · 평형 전하 충돌 속도 무관 (n₀ 10–32 회 [우리 산술]) · 코팅이 부호를 바꿈 · RH↑ → 대전↓.
> σ ≈ 10⁻⁵ C/m² 이면 5 µm 접촉 영상력 ≈ 매끈한 구 JKR 의 10⁻³ · 비 ∝ D → CG parcel 에서 f 배 부풀어짐 [우리 산술].
> ⛔ 배터리·황화물 자료 없음 · k_c·z₀ 맞춤 상수 · 최저 RH 0.1.

> 2026-10-13 추가 — `gandla2026_layered_cathode_degradation_diagnostics_review` — 혼합 시간 축 없음 · NMC–LGPS 계면상이 '물리 혼합 뒤' 생김 (그림 7h) — 긴 혼합의 화학 교란 후보 (모델 밖).
> 2026-10-13 추가 — `kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation` — 순서만 바꾼 PGP (Thinky 2000 rpm × 2 min × 5, NCA + PTFE 먼저) 가 섬유 (< 20 vs 50–100 nm) · 과립 강도 (C₁₀ 1.832 → 3.889 kgf/mm²) 를 바꾼다는 보고 — 단 GIDE 에 혼합 에너지 추가 · "rpm · 시간 늘리면 손상만" 은 데이터 없음 → 믹서 V2 는 '순서' 와 '시간 · 에너지' 를 두 팔로.
> 2026-10-13 추가 — `pan2026_thesis_rate_capable_energy_dense_cathode_composites` — 같은 조성 메카노퓨전 코어-셸 (LMO/LFP) 대 단순 혼합: C/20 차 ≈8 % 인데 0.5 C 43 vs 95 mAh/g (LFP 30 wt%) — 직렬 셸 효과는 율 축에서만 드러난다 (V1 은 율 3 수준 이상 · 액체 LIB).
> 2026-10-13 추가 — `lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode` (팔로우 랩 · 건식 음극) — 혼합 = Thinky ARE-310 예비 혼합 (rpm · 시간 미기재) + 막자 손 반죽 → 혼합 시간 · 에너지 0 건 · V2 앵커 불가 · 비교는 프라이머 제거 + Li 추가를 함께 바꾼 2 점 (2×2 없음) = V1 교락 경고 사례.
> 2026-11-16 추가 — `han2024_fec_mitigates_ptfe_decomposition_dry_thick_graphite_anode` [Han24] (팔로우 랩 건식 음극 레시피 · FEC 전해질의 원전) — 흑연 : CB : PTFE 96 : 1 : 3 · ARE-310 (Thinky) + 지르코니아 볼 5 mm + 와류 혼합기 예비 혼합 → 막자 전단 반죽 → 섬유화가 모자라 '반으로 접어 반복 압연' → 14.4 mg/cm² — rpm · 시간 · 접기 횟수 · 롤 하중 0 건 (lee2026_li · kim2026 와 같은 빈칸) → 믹서 V2 앵커 불가 · 같은 24.8 mg/cm² · 1.3 g/cc 에서 슬러리 음극은 압연 뒤 갈라지고 건식은 안 갈라짐 (사진 정성) = 공정이 압연 중 균열을 바꾼다는 정성 표지뿐.
> 2026-11-22 추가 — `lee2025_pvp_ptfe_binary_binder_dry_thick_graphite_anode` [LeeJ25] (팔로우 랩 · 같은 건식 음극 레시피 + PVP 0.5 wt%) — 행성 혼합기 예비 혼합 → 막자 · 공이 전단 반죽 → 롤투롤 캘린더 → 자립 시트 → 전처리 Cu 라미네이트 — 혼합기 기종 · rpm · 시간 · 롤 하중 · 간극 · 온도 · 횟수 0 건 ([Han24] · lee2026_li · kim2026 와 같은 빈칸) → 믹서 V2 · 압연 앵커 불가 · 30.16 mg/cm² (9.9 mAh/cm²) 건식 음극의 두께 · 밀도 미인쇄 · 같은 부하 (10 mAh/cm²) 습식 전극은 갈라지고 떨어짐 (사진 정성).
> 2026-11-22 추가 — `kwon2024_low_resistance_dry_ptfe_lfp_thick_electrode` [Kwon24] (팔로우 랩 · 건식 LFP 양극) — LFP + Super P + PTFE (F-104) 를 행성 혼합기 (ARE-310) + 막자로 섞고 60 °C 에서 눌러 Al 에 라미네이트 → 캘린더 2.3 g/cc — rpm · 시간 · 막자 반죽 시간 · 압착 하중 · 캘린더 하중 · 간극 · 횟수 0 건 ([Han24] · [LeeJ25] · lee2026_li 와 같은 꼴) → 믹서 V2 앵커 불가 · 공정 세 단계 서술 (전단 혼합 → 압연 · 캘린더 → 라미네이트) 의 출처는 참고 [18] (Shin 2022 · 카드 없음).
> 2026-11-23 추가 — `zhang2026_mixing_sequence_shear_speed_ptfe_fibrillation_dry_graphite_anode` [Zhang26Mix] (건식 PTFE 흑연 음극 · 95 : 3 : 2 · 액체 LIB) — **투입 순서 × rpm (2 × 3)**: TSM (흑연 + Super P → 2000 rpm 10 min → PTFE → 고속 2 min) ↔ OSM (셋 함께 → 같은 2000 rpm 10 min → 고속 2 min) × 5000 / 10000 / 15000 rpm — OSM-10000 이 분말 F 분포 · 섬유망 · 막 저항률 3.46 Ω·cm · 인장 1.112 N · 0.5 / 1 C 225.88 / 80.16 mAh/g 로 최선 · 믹서 기종 · 투입량 · 온도 · 에너지 0 건 · 균일성 = 네 자리 표본 SEM-EDS (지수 없음) → 믹서 V2 앵커 불가 · '순서' 와 '시간 · 에너지' 를 두 팔로 두라는 근거 하나 더 (`kim2026_pregranulation_…` 와 같은 방향: PTFE 가 카본블랙과 먼저 단독으로 만나지 않게).
> 2026-10-13 추가 — `kissel2026_mechanofusion_derived_cathode_composite_microstructures_scalable` — 고강도 믹서 메카노퓨전의 거친 입자 DEM (Rocky · Thornton–Ning · 점착 없음 · 단일 종) 응력강도 SI_CG 0.0064–0.355 J/kg (1,000–10,000 rpm) 가 XPS 피복을 정하고 SN_p 로는 대체 안 됨 · 같은 조성 80:20:3 의 3.45 MPa 공극률 0.444 → 0.295 (원자료) · 순 동력 시뮬/실험 0.51–1.29 (저속 절반) · SI 절대값은 Frankenberg 2024 와 6–9 배 달라 모델 의존.
> 2026-10-13 추가 — `kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode` — 반죽기 · 압출기 rpm → 전단 응력 (COMSOL 멱법칙, K · n 미기재) → 입자 하중 압력 → 미시 FEM → GPR 사슬의 선례 (10 rpm = 13.49 · 700 rpm = 13.6 MPa = 시뮬레이션 격자점) · 시간 축 데이터 없음 → 수치는 옮기지 않고 믹서 계획 D10 강도 사상의 선례로만.
> 2026-10-13 추가 — `kim2012_lno_lco_surface_energy_morphology_dft` — 청정 DFT (GGA+U · 48 원자 비수렴) 에서 LiNiO₂ γ 는 모든 면에서 LiCoO₂ 의 43–65 % · 최저 (003) ≈0.19–0.20 J/m² 도 LPSCl 면당 γ (0.10–0.37) 대비 비 0.5–2.0 → 논지 문턱 0.31 위 · F(SE→AM)/F(SE–SE) 1.3–4.0 [카드 산술] · LH 의 AM/SE γ 비 (10³–10⁶) 는 청정 DFT 범위 (≈0.5–20) 밖 · CED 입력 W 로 쓰지 않는다.
> 2026-10-13 추가 — `begat2004_cohesive_adhesive_balance_partII_fine_particle_delivery` — Part I CAB → 환산 혼합 계수 Λ₁₂ = F_ad/F_co (기준 1): 16.88 → lactose 위 균일 (함량 RSD 4.2 %) · 0.22 → 덩어리 (28.1 %) [인쇄] · Table III = Part I Table II 행 정규화 [우리 산술] · 덱 LC 의 SE→AM : SE–SE ≈ 1.8/2.2 ≈ 0.8 = '꺼림' 쪽 [우리 산술 · 추정] · ⛔ 두 다른 약물 · 혼합 조건 하나 · 운반체/약물 ≈ 2–2.5.
> 2026-10-13 추가 — `egermann1983_ordered_vs_interactive_mixture_nomenclature` — 'ordered' = 혼합 정도 σ < σ_R (Lacey M > 1) 에만 · 'interactive'/'non-interactive' = 혼합 유형 (Egermann · Orr 공저 제안) · 상호작용 분말의 최선 = 의사무작위 (M = 1) · 실제로는 미분 덩어리가 덜 깨져 불완전 → 드럼 M > 1 은 σ_R 정의부터 · 코팅 팔을 '정렬 혼합' 으로 부르지 않기.
> 2026-10-13 추가 — `grey1969_hausner_ratio_metal_powders` — Hausner 비 이름의 원전 (T.D./A.D. · 눈금 실린더 · 150 회 탭) · 건조 구리 셋에서 HR ↔ 동적 안식각 β · Hall 유량 (세 점) · 기름 점착에 둔감 (1.09 → 1.07, α′ 32 → 56°) · 모양에 민감 (1.08–1.55) · 탭 150 → 250 회에 HR +1.3–2.7 % → D3 앵커는 HR 단독으로 세우지 않기 · 탭 SOP 고정.
> 2026-11-06 추가 — `schmitt2026_chemomech_stability_dry_cathode_separator_sheets` — 볼밀 예비 혼합 (ZrO₂ · 140 rpm 30 min · 1 g) 뒤에도 펠릿 양극 단면에 >20 µm LPSCl 입자 · 덩어리가 남고, 80 °C 막자 PTFE 섬유화 (≈20 min 손 갈기) 가 그것을 더 잘게 · 고르게 만든다 (ToF-SIMS 지도 해석 · 정성 · *"particles and/or agglomerates"*) — 논지 §2-4 *"혼합 = 덩어리 깨기"* 와 같은 방향의 배경 관찰 하나 (PTFE · 압력 · 밀도와 교락 · 입도 측정 없음 · P1–P3 근거 아님 · LiNbO₃ = 보호막이라 논지의 SE 선코팅도 아님).
> 2026-11-12 추가 — `morrissey2013_eepa_elastoplastic_adhesion_dem_iron_ore_fines_thesis` [Morr13] — 우리 믹서 접착 꼴 (SJKR CED: F = CED · A) 과 같은 **EDEM linear cohesion F = kA (k = 응집 에너지 밀도 J/m³ · 식 3.20)** 를 저자는 JKR · DMT 와 함께 **탄성 접착 = 응력 이력 없음** 으로 분류 (§3.4.3 · p.63) — 저응력 혼합 · 충돌에는 맞지만 '혼합 뒤 압밀 강도' 를 같은 꼴로 읽으면 안 된다는 근거 · 접착 ↑ → 충전이 느슨 (Δγ 5 → 25 J/m²: 초기 다공도 0.532 → 0.564 · 표 6.4) · 전역 감쇠도 충전을 바꿈 (없음 0.516 ↔ 0.75 에서 0.554 · 표 6.10) → 붓기 · 혼합 보정 때 감쇠 설정을 고정 · 기록 · 사일로 (쌍구 R 2 mm · G 50 MPa · ≈ 61,000 개) 에서 Δγ 0 → 12.5 J/m² 에 배출률 0.98 → 0.84 kg/s · 12.5 에서 임시 아치 · 15 에서 막힘 (표 8.2 · p.222–255).  ⛔ 수분 (모세관) 접착 · mm 입자 — 값 전이 금지.

> 2026-11-12 추가 — `kawaguchi2018_dry_coating_model_se_particle_powtec` — 전고체 복합 입자에 건식 코팅을 처음 썼다는 저자 주장 (*"there is no attempt to use dry coating processes to produce composite particles for all-solid-state batteries"* p.582 · 모델 물질 Na₂SO₄) · **혼합 세기 세 점의 정성 사다리**: 진동 혼합기 1 min = 게스트가 덩어리로 남고 NCM 안 덮임 (*"agglomerated due to lower external force"*) → 손 막자 30 min = 부분 피복 · NCM 일부 응집 → 충격 블렌딩 (Hybridizer NHS-0 · 16,000 rpm = 끝 선속도 98.9 m/s [카드 산술] · 5 min · 고체 ≈0.55 vol% [카드 산술]) = 완전 피복 · NCM 파손 없음 (SEM).  순 게스트 30 → 20.24 wt% (벽 부착 *"may be"*) · 탭 / 겉보기 밀도 비 1.59 · 1.37 · 1.41 [카드 산술 — Table 2].
> · ⛔ 표면 에너지 · 점착력 · 응집의 원인에 대한 말 · 값 없음 → 논지 (γ_A/γ_S) 의 근거로 쓰지 않는다 · 우리 드럼 믹서 DEM (강체 구 + CED · 조밀 흐름) 은 이 사다리의 앞 두 점 (혼합 · 응집) 만 다루고 셋째 (소성 변형 · 합체) 는 못 다룬다 · 유동성 대리로 HR 하나를 쓰지 않는다 (위 `grey1969_hausner_ratio_metal_powders` 줄).

> 2026-11-12 추가 — `chandratilleke2010_blade_speed_flow_mixing_cylindrical_mixer` — 같은 그룹 2 날개 수직 믹서 DEM (단분산 5 mm · 비점착 · 16,000 개 · 2–100 rpm · 속도마다 런 1 회): **시간으로는 빠른 날 · 회전수로는 느린 날** (M ≈ 1 = 2 rpm 4 회전 ↔ 100 rpm 6 회전 · 판독 평탄값 ≈ 0.98–0.99) · 혼합 에너지 27.6 ↔ 65.5 J (58 % 절감 · 시간 33 배) · 저자 설명 = 팽창 (공극 0.54 → 0.63 [판독]) 이 칸 입자 수를 줄여 S² ↑ (S_R² 를 고정했을 때의 이야기 [카드 추론]) · 원심력이 확산 혼합을 늦춤.  ★ 우리 믹서 Lacey 와는 **이름만 같다** — S₀² 이론 pq ↔ 런 t₀ 실측 · 칸 입자 수 가중 ↔ 같은 무게 · 이항 S_R² ↔ 균일 삽입 런 실측 · 칸당 ≈ 70–100 개 ↔ n_eff ≈ 3.6–3.7 → 네 칸을 결과 전 등록에 적는다.  ⚠ 저자 스스로 100 rpm 정상 B–W 접촉 비 상승을 *"softer particles"* (E 10⁹ → 2.16 × 10⁶ Pa · 시간 간격용) 탓으로 돌린다 (p.5473) → 우리 s1 · s2 접촉 지표의 E · 판정 거리 민감도를 등록 대상으로 · Table 1 = 2012 PSMI 카드가 [미확인] 으로 남긴 힘 · 토크 식 (Hertz 꼴 법선 · Mindlin–Deresiewicz 꼴 접선 · δ_n^{1/4} 감쇠 · 방향 일정 구름 토크).

> 2026-11-12 추가 — `stewart2001_dem_pept_bladed_mixer_detailed_comparison` [Stew01] — 같은 그룹 믹서 DEM 계보의 **실험 검증 원전** (Chandratilleke 2010 ref 10 · 2012 ref 12): 지름 249 mm · 날 높이 40 mm · 1 rad/s · 유리구 4.5–5.5 mm 2.8 kg ↔ 모의 단분산 5 mm × 16,000 · dt 5 × 10⁻⁵ s · E 2.16 × 10⁶ N/m² 고정 · 마찰 다섯 경우 (μ_s 0.2–0.5 · μ_r 0–0.05 mm) · 날 영역 뺀 속도장 r² 0.80–0.95 · 기준 충족 셀 25–61 % (표 2) · μ_s 0.2 → 0.3 큰 변화 · 0.3 → 0.5 작음 (*"determined largely by geometric factors"*) · *"no one set of assumptions was best"*.  ⚠ 연화 E 를 바꾼 팔 · 실제 유리 E · 낮춘 이유가 없다 — '연화 정당화의 근거' (2012 카드 L305 표기) 가 아니라 **E 고정 유동 검증** · 검증 범위 = 1 rad/s 한 속도 (2010 의 2–100 rpm · 2012 의 20 rpm 은 밖) · 뒤 논문의 마찰 한 벌 (μ_s 0.3 · μ_r 0.05 mm) = case D (49 % · 날 근처 · 느린 더미에서만 기준 충족).  우리 믹서 (점착 CED · 크기비 · 드럼) 로 값 전이 금지 — 가져올 것은 장 단위 · 영역별 검증 꼴.

> 2026-11-12 추가 — `thorntonyin1991_oblique_impact_elastic_spheres_adhesion` [TY91] — **접착 충돌의 '붙는 속도' 식 · 값은 이 논문에 없다**: *"the computer-simulated experiments identified critical impact velocities, above which particles bounce and below which particles stick together; as expected, the observations agreed with the predictions of JKR theory, see Reed [21] … This will be the subject of a subsequent paper"* (p.13) · 반발 계수 곡선 0.  이 논문의 접착 계산 하나 (γ 0.2 J/m² · v_rel 0.1 m/s · R 100 µm · E 70 GPa) 의 정면 충돌 소산 [판독] 0.7–1.1 % ↔ `thorntonning1998_…` 식 52 · 54 [다른 카드] 로 V_s 9.5 mm/s · 0.90 % [카드 산술].
> · 우리 믹서 dev-u *"SE–SE 붙는 속도 상한 18.7 · 46.6 mm/s (벽 103 · 지금 모델 0.16)"* [우리 · CLAUDE.md] 와 꼴 비교 (판정 없이): JKR 꼴 V_s ∝ Γ^{5/6}R^{−5/6}E*^{−1/3}ρ^{−1/2} 의 포획 에너지 = 접착 이력 고리 (닿을 때 −8Pc/9 로 뛰어듦) · SJKR (힘 = CED × 겹침 면적 · 겹침의 한 값 함수) 은 고리 넓이 0 → 붙음은 감쇠가 정한다 [카드 해석 · `johnson1971_jkr_surface_energy_contact_elastic_solids` L222 와 같은 방향] → **같은 꼴이 아니다** · 연화 E (÷ 18) 는 JKR 꼴이면 V_s × 2.62 [카드 산술] · 우리 dev-u 산술의 식은 이 카드가 보지 않음 [미확인].
> · 비스듬한 충돌에서 접착은 작은 각 (≤ ≈ 22°) 에서 입자를 처음 경로로 되튀게 하고 (그림 15b · 중심 반발각 ≈ −0.95θ [판독]) · θ 25° 소산을 ≈ 0.05 → 0.21 로 키우며 (그림 6 보간 ↔ 그림 17 [판독]) · 임계각은 속도가 낮을수록 커진다 (서술만 · p.12–13) — 낮은 속도 · 비스듬한 접촉의 정성 지도 (탄성 · 두 구 · 값 전이 금지).

> 2026-11-13 추가 — `haervig2017_jkr_adhesion_rolling_reduced_stiffness_dem` [Haervig17] — **강성을 낮출 때 점착을 다시 맞추는 규칙의 원전 (단순 JKR · 단일 충돌 · 탄성 + 감쇠 · 소성 없음)**: 분리 에너지 (평형 겹침 → 겹침 0) 일정 ⇒ γ_mod = γ(E_mod/E)^{2/5} (식 24 · 부록 A: γ^{5/3}/E^{2/3} 불변 · Gu 2016 vdW 판과 같은 기준 · p.4) · 이진 정면 반발이 E_mod/E 10⁻³–10³ 에서 평탄 (그림 8 · e 0.3 · Ad 5 · 10 · 20 · 40 = 0.884 · 0.745 · 0.323 · 0 [판독]) · PSL ⌀1.27 µm → 석영 5 m/s 충돌의 v_final −3.593 m/s 가 E_mod/E 1 · 0.1 · 0.01 에서 같고 시간축만 10^{0.4} 배 (그림 13 [판독] · 카드 재계산 넷째 자리 일치) · 대가 = 떼는 힘이 (8/9)·3πRγ_mod 로 감소 (p.4 · p.9) · 조밀 충전에서 E_mod/E < 10⁻³ 경고 (원문은 [8, 9] 인용만).
> · ★ 우리 믹서 SJKR (CED × 겹침 면적) 로 옮기면 [카드 산술 · 이 논문 밖]: 분리 에너지 W_sep = (81/80)π⁵R\*³CED⁵/E\*⁴ → 에너지 보존 = CED ∝ E\*^{4/5} ↔ 우리 F₀ 보존 = CED ∝ E\*^{2/3} (`johnson1971_jkr_surface_energy_contact_elastic_solids` §7-1 — 떼는 힘 · Bo_code 그대로 = 이 논문 그림 3 의 '강성만 낮춤' 쪽) → SE–SE ref ×20 에서 CED 77,057 ↔ ≈114,900 J/m³ (1.49 배) · F₀ 규칙 아래 W_sep × 0.136 · 붙는 속도 × 0.37 (감쇠 고정) · soft SE (E_mod/E ≈ 4.5 × 10⁻⁴) 는 원문 경고 문턱 10⁻³ 아래 · 에너지 보존이면 떼는 힘이 실물의 0.046 배 — 두 불변량이 22 배 갈린다 → `alizadeh2018_dem_adhesion_calibration_segregation_heap` L236 의 '어느 불변량을 지키나' 를 등록 문서에 적을 일.
> · ⚠ 단순 JKR · SJKR 은 접착 이력 고리가 0 (닿을 때 · 뗄 때 같은 힘 경로) → 붙음은 감쇠 e 가 정한다 (카드 재계산: e → 1 이면 0.05–2 m/s 모두 되튐) → dev-u 붙는 속도 산술에 e · 감쇠 꼴을 같이 적는다 · 값 (PSL · 무차원 · Krijt 맞춤값) 전이 금지.

> 2026-11-12 추가 — `morenoatanasio2007_contact_stiffness_surface_energy_fluidization_cohesive_dem` [MA07] — **떼는 힘 보존 ≠ 거동 보존**: 같은 F_OFF (0.854 µN) · 같은 Bond 수 (68 [카드 산술]) 에서 강성만 1000 배 바꾸자 점착 침대 (γ 3.7 mJ/m²) 의 유동화 여부가 갈렸다 (κ 50 = 덩어리 · 채널 · κ 50,000 = 유동화 · p.190–192 · Fig. 9–12).  저자 기전 = *"larger deformation … need more energy to break the interparticle contacts"* (p.192 · *"likely"*) — 카드 산술: 분리 일 F_OFF²/(2κ) + F_OFF·z_min 의 비 C/D ≈9.4 (z_min ≈1 nm 는 Xu 2001 값에서 빌림 · 이 논문에 없음).
> · 우리 믹서 SJKR (`johnson1971_jkr_surface_energy_contact_elastic_solids` §7-1) 로 옮기면: 분리 일 W_sep = (81/80)π⁵CED⁵R\*³/E\*⁴ [우리 산술 · 바로 위 [Haervig17] 블록과 같은 식] · F₀ 보존 규칙 (CED ∝ E\*^{2/3} = JKR 등가 W 보존) 아래 **W_sep ∝ E\*^{−2/3}** → E_ref ×20 = ÷7.37 · ref2 ×40 = ÷11.7 [우리 산술 · 덱 배수 = CLAUDE.md 믹서 줄] — 실제 JKR 도 같은 W 에서 분리 에너지 규모 ∝ W^{5/3}R^{4/3}E\*^{−2/3} 라 방향 자체는 물리적이고, 문제는 E 가 계산 · 보정 손잡이일 때다 [카드 해석].
> · 쓸 곳: 확인 블록 · dev 팔의 결과 전 대조 항목에 쌍별 분리 일 · 평형 겹침을 Bo 와 나란히 적는다 (제안 · 등록 문서는 고치지 않음).  ⛔ 넘지 말 것: *"이 논문이 우리 믹서 결과가 바뀐다는 것을 보였다"* (유동화 ↔ 드럼 · 선형 ↔ Hertz + SJKR · 98 µm ↔ parcel · 네 점 한 번씩) · *"×20 이면 결과가 7 배 바뀐다"* (일의 비 ≠ 거동의 비).  ★ [Haervig17] 와 겹치면: 강성을 바꿀 때 떼는 힘과 분리 에너지를 함께 지킬 수 없다 — [Haervig17] = 분리 에너지 일정 (γ_mod = γ(E_mod/E)^{2/5} · 떼는 힘 감소) 으로 충돌 붙음 · 되튐 보존 ↔ [MA07] = 떼는 힘 일정에서 점착 침대 유동화가 갈림 → 우리 F₀ 보존은 [MA07] 쪽 불변량 [카드 해석].

> 2026-11-16 추가 — `nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch` — 같은 NCM622 · Li₆PS₅Cl · C65 조성에서 **무바인더 막자 손혼합 펠릿 ('건식 혼합') ↔ NBR · 자일렌 슬러리 시트** (370 MPa · 30 °C): GITT 피복 25.2 → 17.5 % (NCM 70 wt%) · 15.4 → 14.0 (80) · 12.9 → 5.8 (85) [인쇄 표 1] = 슬러리/건식 0.45–0.91 배 · R₂ 1.6–4.4 배 · 0.1C 용량 −18 ~ −35 mAh/g [카드 산술] · NCM + SE 건식 볼밀 예비 혼합 (Thinky 1000 rpm 6 min) = W85L 피복 5.8 → 9.4 % · 용량 95 → 127 (표 1 · 본문 92 → 129) · 0.5–1C 이득 없음 (SI S8).  → 우리 무작위 초기 침대 (혼합 축 없음) 와 실전극 사이에 **공정 경로만으로 전기화학 접촉이 0.45–0.91 배 움직이는 폭**이 있다는 실측 표지 · 믹서 코팅 팔의 이득은 율 셋 이상에서 확인 (위 pan2026 줄과 같은 교훈).  ⛔ '건식' = 손혼합 (PTFE 건식 공정 아님) · 피복 = 전기화학 (GITT ÷ BET) — 우리 기하 피복 · lee2024 SEM 피복과 절대값 비교 금지 · 'SE 층이 AM 을 감싼다' 의 근거로 쓰지 않는다 (원문 = '2D contacts' · 피복 ≤ 25.2 % · 감싼 그림은 예비 혼합 모식도뿐).

> 2026-11-16 추가 — `sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking` [Sakuda16] — **작은 SE (d50 3.8 µm · φ 0.1 mm ZrO₂ 볼 습식 분쇄) 를 vortex 혼합기로 1 분 건식으로만 섞어도 330 MPa 성형 단면에서는 NCM 이 SE 기지에 고르게 흩어지고, 큰 SE (16 µm) 는 NCM 덩이 · SE 덩이로 갈린다** (p.114–116 · Fig. 2 · 정성) · 저자 규칙 *"At least, D_SE should be smaller than D_NCM"* (d50 비 0.40 · 0.72 균일 ↔ 1.70 · 3.02 불균일 [카드 산술]) · *"similar to those prepared using SE-coated electrode particles"* (코팅 시료 없음 · 문헌 형태와 견준 말).
> · 혼합 질의 판정 시점: 이 논문 = 압밀 **뒤 단면** ↔ `kawaguchi2018_dry_coating_model_se_particle_powtec` = 같은 '1 분 진탕 (진동 혼합기)' 의 **분말** (Na₂SO₄ 모델: 게스트가 덩이로 남고 NCM 안 덮임) — 같은 짧은 혼합이 두 시점에서 다르게 읽힌다 → 믹서 대조 항목에 판정 시점 칸 · 분쇄 SE 분말 자체가 큰 덩이 (Fig. 1h · 가로 ≈90–100 µm [판독]) 인데 압밀이 그 덩이를 푼다는 직접 자료는 없다 (혼합 시간 축 · 혼합 지수 · 기공률 0).

> 2026-11-16 추가 — `hayakawa2023_dry_coated_composite_particles_conductive_additives_ab_vgcf` [Hayakawa23] — **건식 충격 블렌딩 코팅의 투입 ↔ 순 조성 · 도전재가 껍질에 들어가는 조건**: 헵테인 초음파 예비 혼합 (CA 포함) → 393 K 감압 건조 → Nara 장치 10.0 g · 13,000 rpm · 5 min (Ar · 이슬점 < 193 K · 조건 = [13,16] 최적화 · 회전자 지름 · 선속도 · 에너지 [미확인]) — 순 SE 는 투입의 54–63 % 만 남고 (벽 부착 · AM 추적자 [카드 산술]) · VGCF 는 투입을 2 배 (2 → 4 wt%) 해도 순 VGCF/SE 8.9 → 9.8 × 10⁻² (SI 그림 S1 · 순 최대 ≈1.6 wt%) · AB 는 순 2.79 wt% 로 오히려 늘었다 (투입 2.0 · 원문 설명 없음) — 믹서 Ⓒ 의 코팅 팔을 등록할 때 '투입 ↔ 순' 두 칸과 탄소 자리 (껍질 안 / 입자 사이) 판정 근거를 같이 적는다 · 같은 그룹 같은 장치 = `kawaguchi2017_dry_coating_parametric_na2so4_model_se` · `nakamura2020_dry_coating_ncm_li3ps4_core_shell` · `kawaguchi2023_doe_electrode_fabrication_dry_coated_ncm_lps` (이 논문을 인용 · 이 논문이 1 년 먼저).

> 2026-11-16 추가 — `kissel2025_cathode_mixing_quality_cam_utilization_reproducibility_press_cells` [Kissel25] — **혼합 질은 평균이 아니라 셀 간 흩어짐으로 드러났다**: 같은 재료 · 조성 · 조립에서 손 막자 (세 사람 · 15 min) 9 셀 ↔ 미니 진동밀 (30 Hz · 30 min · ZrO₂ 5 mm × 9 / 300 mg) 9 셀의 0.1 C 평균 178.0 ↔ 179.5 mAh/g · CV 5.1 ↔ 1.4 % [인쇄 p.3] · 정적 CAM 이용률 89.0 ± 4.0 ↔ 89.0 ± 1.2 % (모집단 SD [카드 산술 · 원자료 workbook]) · 30 min 에서 진동수 15–20 Hz (배치 평균 이용률 92–93 %) > 30 Hz (88–90 %) · 3 mm 볼 28 개는 한 배치 나쁨 · 한 배치 좋음 (SI 절 S1 · 배치당 셀 3 개) · SE 의 *"mean and width of particle size distribution, particle adhesion forces, and mechanical characteristics influence the quality of mixing"* (p.9 · 값 없음).
> · 우리 믹서 축 대응 [카드 추론]: 우리 혼합 지표 (Lacey M · E_XY = 조성 균일) 와 이 논문의 혼합 질 (1 차 혼합도 = 연결된 CAM 몫 · 셀 간 흩어짐) 은 **다른 양** — 믹서 → 압밀 → 접촉망 사슬을 세우면 판정 지표를 '시드 간 연결 몫 분포 (평균 + SD)' 로 둔다 · 믹서 모사는 응력 강도 · 응력수 (Kwade [63] · `frankenberg2024_dem_high_intensity_mixer_assb`) 를 권할 뿐 이 논문에 값이 없다.  ⛔ 복합체 미세구조 영상 없음 (혼합 → 미세구조는 추론) · 진동수 효과의 원인 (SE 열화) 은 추정 · workbook ≠ 그림 판 (배치 11 · 12 질량 · 그림 6a 점 집합) → 수치는 카드 §3-7 · §3-8 의 표지와 함께만.

> 2026-11-22 추가 — `kim2013_mixing_method_dry_wet_ball_mixer_lco_li2s_p2s5_composite_cathode` [Kim13] — **같은 조성 · 세 혼합 (건식 손 막자 ↔ 초음파 + 톨루엔 습식 손 막자 ↔ 초음파 + 습식 고속 볼 믹서) 의 셀 성능 차**: LiCoO₂ : 78Li₂S·22P₂S₅ 유리세라믹 : Super P = 39 : 59 : 2 wt · 약 195 MPa (4 metric tons · Ø16 mm [카드 산술]) 성형 뒤 압력 해제 · In 반쪽 코인셀 — 첫 방전 60.6 · 91.0 · 112.7 mAh/g [판독 Fig. 4a] · 50 사이클 유지 63 · 49 · 75 % [인쇄 p.479] (초록은 73 %) · 계면 저항 1 사이클 충전 1345.3 · 754.7 · 407.1 (표 2 · 방법 1 ÷ 3 = 3.3–4.0 배 [카드 산술]) · ΔV 0.157 · 0.111 · 0.083 V (표 1) — 덩어리 = LiCoO₂ + Super P (*"held together by weak and physical van der Waals forces"* p.478 · EDX 정성) · 습식 = '흐를 만큼만' 용매를 남긴 반죽 뒤 130 °C 건조 (묽은 슬러리는 크기 · 밀도 · 모양 차로 편석 · p.477).
> · 우리 믹서 축 대응 [카드 추론]: 이 논문의 '혼합 질' 은 숫자화되지 않았다 (혼합 지수 · 덩어리 크기 · 피복 · 기공 0 건) → 우리 Lacey M · 접촉망 지표와 수치 대조 불가 · 방법 1 → 2 는 용매 · 초음파 · 130 °C 건조를 함께 바꾼 교락이고 깨끗한 쌍은 2 ↔ 3 (습식 장치만) 하나 · 응집 서술은 AM + 도전재 덩어리라 SE–SE 응집 (논지 γ_A/γ_S) 의 근거가 아니다 · 압밀 DEM 의 초기 침대 (무작위 비중첩 삽입) 는 '잘 섞인' 쪽 가정 하나라는 정성 경고.
> · ⛔ 넘지 말 것: 습식 (톨루엔 · 초음파) 결과를 건식 드럼 믹서 모델의 앵커로 쓰지 않는다 · 셀 = 그림당 곡선 하나 (반복 · 오차 없음) · 그림 3 의 곡선 끝값 (범례 색이 그림 4–6 과 반대 · 본문 139 / 113 이 그림에 없음) 은 인용하지 않는다.

> 2026-11-22 추가 — `zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane` [Zhang21Mem] — **건식 SE 막의 한 줄 공정 조건 (믹서 · 캘린더 모델의 입력 칸 예)**: SE 99.8 + PTFE 0.2 wt% (Mw 10⁶–10⁷) · ZrO₂ 단지 · 행성 볼밀 PM200 **200 rpm · 5 min · 볼 : 재료 5 : 1** (무게) — 섬유화 + 균일 혼합 → 열 캘린더 두 롤 틈 **80 °C** → 자립 연속 막 30 µm · AFM 거칠기 121 nm [인쇄 SI p.2 · p.2].
> · ⛔ 롤 지름 · 틈 · 속도 · 통과 횟수 · 하중 · 볼 지름 · 분량 · 막 밀도 · 기공 없음 → 우리 혼합 · 압밀 모델과 수치로 맞출 수 없다 · 섬유 기하 (굵기 · 길이 · 피복) 는 SEM 정성 (그림 1f) 뿐.

> 2026-11-22 추가 — `hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode` [Hayakawa22] — **수평 고전단 믹서 (칼날 3500–25,000 rpm · 팔 30–600 rpm · ≈100 ml) 의 첫 황화물 AM + SE 건식 혼합**: 30.0 g · 84 : 16 wt% · 팔 100 rpm · 30 min · 칼날 5000 · 12,500 · 25,000 rpm 한 인자 세 수준 + 막자 · 습식 대조 — 칼날 ↑ → AM 크기 SE 덩어리 해쇄 (≥ 12,500 rpm) · SE 가 AM 에 부착 (25,000 rpm · SEM/EDX 정성) · AM PSD 그대로 (깨짐 없음) · **SE 가 벽에 붙어 순 SE 16 → 14.0 · 13.5 · 12.2 wt%** (투입 SE 의 14.5 · 18.1 · 27.1 % 손실 [카드 산술 · AM 추적자]) · σ_e 6.77 → 3.94 · σ_ion 4.28 · 4.90 · 4.25 × 10⁻⁵ S cm⁻¹ (분산 ↑ 과 SE 몫 ↓ 의 상쇄 — 원문 인정) [판독 그림 5] · 2 C 방전 94.9 (고전단) vs 37.8 (막자) · 40.4 (습식) mAh g⁻¹ · 1 C 20 사이클 유지 96.8 · 69.0 · 91.4 % [판독] (본문 97 · 69 · 92 %).
> · 우리 믹서 축 대응 [카드 추론]: 혼합 지수가 **0 건** (영상 서술 · 시야 하나) → 우리 Lacey M 과 수치 대조 불가 · 줄 수 있는 것 = 실험 꼴 (한 인자 세 수준 + 대조 공정 둘 + 순 조성 UV–vis + AM PSD + 압분체 σ 쌍 + 셀) · '벽에 붙어 빠지는 SE 몫' 을 상별 유지 부피와 견줄 방향 · 자릿수 · 논지 (SE–SE 응집 ↔ SE→AM 부착) 와 방향은 어긋나지 않지만 AM 이 LiNbO₃ 코팅 NCM523 이고 비코팅 대조 · γ · 부착력이 없어 판가름 수 (γ_A/γ_S) 를 주지 않는다.
> · ⛔ 넘지 말 것: 칼날 지름 · 선속도 · 에너지 · 온도 · 채움률 (30 g / ≈100 ml 뿐) 미기재 → 회전수를 응력 강도로 옮기지 않는다 · 회전수 ↔ 순 SE 몫 교락 · '코팅' 은 원문 주장이 아니다 (부착 · 정성) · 3.2 절 고전단 = 3.1 절 25,000 rpm 과 같은 자료 (그림 5 ↔ 9 · 7 ↔ 11 · 12 · 그림 4c ↔ 8a 영상).

> 2026-12-27 추가 — `nakamura2023_sulfide_se_wet_milling_coalescence_dry_coating_ncm` [Nakamura23] (H. Nakamura · T. Masuyama · S. Ohsaki · S. Watano, *J. Soc. Powder Technol., Japan* 60 (2023) 559–566 · DOI 10.4164/sptj.60.559 · 일본어 · 실험 · 계산 없음 · 비정질 Li₃PS₄ (LPSCl 아님) + LiNbO₃ 입힌 NCM111 5.4 µm) — **우리 SE 점착 (표면 에너지 · 본드 수) 의 근거로 쓰지 않는다.**  본 것은 메톡시벤젠 속 습식 분쇄기의 **합일 (合一 · 입자끼리 한 덩이가 됨)** 이다: 200 MPa 토출 충격식은 가는 입자가 파묻힌 SEM, 링 눌림식은 큰 판의 SEM 에 기댄 저자 풀이.  마른 가루의 응집성 (凝集性) 은 추정 한 문장이다 (p.5 *"推察される"* · 부착력 · 표면 에너지 · 유동성 값 0 건).  간 LPS 가 벽에 붙어 순 LPS 가 줄었다는 저자 풀이 (付着性 · p.5) 는 붙음의 간접 자료일 뿐이다: 크기가 없고, 더 가는 1.2 µm 쪽이 오히려 덜 줄었다.
> · 합일의 입도 근거 (충격식만): 150 → 350 회 통과에 0.7 µm 아래 몫 (부피 분율) 이 0.32 → 0.20 [판독 Fig. 4].  다만 코팅에 쓴 "150 회" 가루 (Fig. 8a) 는 0.23 이라, 350 회와의 차 (0.03) 가 두 "150 회" 의 차 (0.08) 보다 작다 → 크기는 옮기지 않고 방향도 SEM 과 함께만 쓴다.  레이저 회절은 액 속에서 뭉친 것과 합일한 것을 못 가른다.
> · 건식 충격 코팅 (NHS-0 · 16000 rpm · 5 분 · 이슬점 약 −80 °C · 넣은 LPS 15 wt%): 손님 LPS 의 D50 13.8 · 3.4 · 1.2 µm 가운데 3.4 µm 가 가장 고른 막 (SEM/EDX 정성 · 피복률 숫자 없음) · 순 LPS 16.8 · 10.8 · 11.8 wt% (같은 순서) · 0.064 mA/cm² 첫 방전 21 · 133 · 114 mAh/g [판독 ±1.5].  원문의 "630 % 증가" 는 배수 (6.2–6.8 배) 로 읽는다.  "15 % 낮다" (1.2 µm 가 3.4 µm 보다) 는 이 전류의 값 (그림의 첫 회차) 이고 0.26–1.3 mA/cm² 에서는 39–45 % 다.
> · 우리 값과 견준 줄 [카드 산술 · 전제: 모든 SE 가 구 · 다 붙음 · LPS 1.88 · NCM 4.7 g/cm³ · 순 조성]: 1.2 µm LPS 의 양은 NCM 한 층 수용량 (`hersey1975_…` 식 1 · 식 2 · 붙는 분율 f = 1) 의 0.3–0.5 (식과 대표 지름에 따라) ↔ 우리 SE 0.88 · 0.70.  그들은 다 붙어도 많아야 절반쯤이라 낱알이 뭉개져 퍼져야 덮는다.  합쳐지지 않는 구인 우리 믹서 DEM 에는 이 뭉개짐 · 합일이 없다 (위 `kawaguchi2018_…` 줄의 "코팅 상태는 입력" 과 같은 한계).
> · SE 입경 축: "가늘게 갈수록 좋다" 도 "3.4 µm 가 최적" 도 옮기지 않는다 — 갈린 두 가루는 분쇄기 · 고체 농도 (1 ↔ 6 wt%) · 모양 · 분포 폭이 함께 다르다.  이 논문의 D50 은 부피 기준으로 읽혀 (원문에 기준 없음) `nakamura2020_…` 의 개수 중앙값 0.49 µm 와 바로 견주지 않는다.
> · ⛔ 펠릿 상대밀도 0.94 · 0.96 · 0.91 (D50 13.8 · 3.4 · 1.2 µm · 360 MPa · 분모 진밀도와 누른 채인지는 적혀 있지 않음) 를 우리 순수 SE 기공 맞춤에 쓰지 않는다 · ⛔ 합일이 드럼 혼합에서도 일어난다고 옮기지 않는다 (문턱 힘 없음) · 쓸 것 = 코팅 뒤 순 조성을 다시 재는 절차 · 입도 기준 (부피 ↔ 개수) 적기.

> 2026-11-22 추가 — `kim2024_r2r_dry_10mah_nca_cathode_ptfe_two_step_calendering` [Kim24R2R] — **PTFE 섬유화 온도 창 (건식 막 공정의 입력 칸 예)**: NCA : PTFE : CB = 5 : 4 : 1 막 DMA (25–150 °C) 저장 탄성률 400.8 MPa (30.7 °C) → 평탄 357.9–347.0 (60–110 °C · '라멜라 → 섬유') → 325.9 (143.5 °C · Tg ≈118 °C 는 [33] 인용) [판독 그림 2a] · 섬유화 30 °C = 덜 섬유화 (PTFE 덩어리) · 80 °C = 섬유 그물 · 135 °C = 막 (SEM) · 인장 ≈0.43 · 0.86 · ≈0.70 MPa [인쇄] · 면저항 14.18 · 8.07 · 9.78 × 10³ Ω/sq [판독] · CB 가 PTFE 에 박혀 전단을 전한다 ([37]) — CB 를 반은 남겨야 섬유화 (CB : 그래핀 50 : 50 이 최적) · 장비 사슬 = 혼합기 L8-2k → 압출기 HCK 25-24/CPC → 분쇄기 L8-2k → 롤 KRM-80 → 압연기 mp200 (96 : 1.8 : 2.2 · 100 g)
> · 우리 믹서 축 대응 [카드 추론]: 건식 SE 막 · 복합 양극을 PTFE 로 만들 때 섬유화 온도 · CB 닻 역할이 바인더 그물 (따라서 기공 · 도전망) 을 바꾼다는 공정 쪽 근거 · 우리 혼합 모델 (Lacey M) 과 수치 대조는 불가 (혼합 지수 · 시간 · 전단 0 건)
> · ⛔ 혼합 · 섬유화의 시간 · 전단 · 장비 조건 (*"appropriate conditions of time and shear stress"*) · PTFE 입자 크기 미인쇄 · DMA 가열 속도 단위 빠짐 · 액체 LIB NCA (SE 없음).

> 2026-11-22 추가 — `tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode` [Tao23DM] (ORNL · Navitas · J. Power Sources 580 (2023) 233379) — **건식 혼합 '정도' (= 진동 볼밀 Retsch MM400 시간 10 · 30 · 60 분) 의 선례 · 성질마다 최적이 다르다**: 같은 조성 (NMC622 : 카본블랙 : PTFE = 92 : 3 : 5) · 같은 밀도 (≈7.2 mAh/cm² · ≈153 µm) 세 전극에서 박리 접착 5 · 8 · 4 N/m · Rct 228.6 · 183.1 · 240.1 Ω · C/2 79.1 · 88.6 · 59.3 mAh/g · C/2 분극 0.347 · 0.322 · 0.380 V = 30 분 최선 (역 U) · 자립 막 인장 = 단조 (10 분 예압 0.19 MPa 실패 · 30 분 ≈0.41 [판독] · 60 분 0.43 MPa) · 저자 기전 (SEM 정성) = 짧으면 덜 섬유화 · 길면 *"grinding and its generated heat"* 로 섬유가 끊겨 PTFE–카본블랙 막이 NMC 를 덮고 2 차 입자 파쇄 · 세 전극 모두 EDX 에서 탄소 ↔ NMC 가 갈림 (S2–S4)
> · 우리 믹서 축 대응 [카드 추론]: 믹서 V2 (순서 · 시간 · 에너지) 가운데 **시간 팔의 정성 선례** (순서 · 에너지 팔 = 없음) · '조성 균일' (우리 Lacey M) 과 '성질 최적' 은 다른 양 — 이 논문의 최적은 바인더 그물 · AM 파쇄에서 온다 · 같은 역 U 를 황화물 복합 양극에서 **비에너지** 로 준 정본 = `frankenberg2025_milling_dry_processed_sulfide_cathode_microstructure` · 방식 효과 (Navitas TSE NMC811 막 UTS ≈2.79 · 0.73 MPa [판독 그림 S6] > 볼밀 0.43 MPa · 통제 아님) = `wolf2026_extruder_vs_batch_mixing_core_shell_dry_sulfide_cathode` 와 같은 방향
> · ⛔ 넘지 말 것: '30 분' 을 다른 혼합기 · 우리 드럼 믹서의 최적으로 옮기지 않는다 (저자 p.6 · 에너지 미기재) · '과혼합 = 응집 약화' (p.6 · 결론) 는 자기 인장 자료 (60 분 최고) 와 모순 · 고체전해질 없음 · 반복 · 오차 없음.

> 2026-11-23 추가 — `sun2026_fff_printing_extruded_filament_sph_dry_electrode_preprint` [Sun26FFF] (H-7 의 다음 단계 · 같은 1저자 · ChemRxiv 원고 · 동료 심사 전) — **혼합 정보는 없다** (압출 필라멘트를 공급 원료로 받기만 · 조성 F1–F4 · 회전수 · 투입 순서 = SI [미확인]).
> · 필라멘트 출처가 원문 안에서 어긋난다: 방법 절 = *"our upstream DEM extrusion model [36]"* (Paredes-Goyes 2024 · p.9) ↔ 초록 = *"our previously developed twin-screw extrusion model"* (= 서론 [37] = H-7) · DEM 설정은 잇지 않는다 (BC = DEM 구 반지름 2.5 µm → SPH 유체 외피 2.355 µm · LIGGGHTS → LAMMPS RHEO · 같은 것은 AM 반지름 5 µm 와 BC 나노 공극 10 % 가정뿐).
> · 우리 믹서 축 대응: 없음 — H-7 의 '섬유 해상도 실패' 읽기도 이 원고가 바꾸지 않는다 (탄소는 여전히 BC 유효상 안 · σ_BC 1 S/m 가정 · p.21).

> 2026-12-24 추가 — `sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design` [Sun26ML] (P. Sun · F. Fernandez · D.E. Galvez-Aranda · J.-P. Chehab · P. Vigneaux · A.A. Franco, Energy Storage Mater. 91 (2026) 105437 · H-7 의 압출 DEM 을 데이터 생성기로 쓴 ML 대리모형 · 실험 0) — **LHS 70 + 전작 11 = 81 경우 → 마지막 40 기록점 평균 (QSS) → 출력별 IQR → scikit-learn 9 종 (80/20 · 6 겹 CV) → SHAP → 역설계 → DEM 재검증 (목표마다 값 하나 · 반복 언급 없음 · 상대 오차 1.10–8.08 %)**.
> · 우리 LHS → ML 인계 대응 [카드 해석]: 사슬의 꼴이 같다 — 흡수할 것 = 시험 R² 와 CV-R² (± 표준편차) 를 모델마다 나란히 보고 (단, 이 논문의 시험 집합은 독립으로 보이지 않아 CV-R² 만 인용) · 짧은 DEM 앞부분 (A2) 또는 앞부분 + 입력 (A4) 으로 끝값 맞히기 (Fig. 8 · σ_BC R² 0.933–0.939 · 점 20 개) · 최적점 DEM 재실행 고리.  더할 것 = 평균 예측 기준선 · 디자인 공간 holdout · 시드 반복으로 DEM 잡음 바닥 재기 · 역설계 최적점에도 같은 IQR 필터 (이 논문 σ_BC 최적점은 입력 상자 꼭짓점이고 그 DEM 값 0.2785 가 학습에서 뺀 이상치보다 크다).
> · ⛔ 넘지 말 것: 고른 모델 CV-R² 는 0.52 · 0.47 · 0.74 (시험 R² 는 시험 집합이 독립으로 보이지 않아 인용하지 않는다) · 기술자 정의가 흐리다 (V_f 정의 두 곳 반대 · BC 연결도 ≈ 전작 σ_e/10 S m⁻¹ [카드 산술]) · Table S1 포아송비 열 = 영률 열 복사 · 용융 압출 축척값이라 숫자 전이 0.

> 2026-11-23 추가 — `li2003_cohesive_mixing_segregation_pairwise_bond_hierarchy` [Li03] (H. Li · J.J. McCarthy, *Phys. Rev. Lett.* 90, 184301 (2003) · 실험 + 쌍별 힘 비 해석 · 액체 다리 (물 ≈1 vol%) · mm 유리 / 아크릴 구 · 준 2D 드럼 (지름 ≈14 cm · 6–9 rpm · ≈30 바퀴 점근) · 계산 모델 없음 · 판정 = 사진 정성) — **쌍별 입상 Bond 수의 '순서' 가 혼합 ↔ 분리를 정한다**: 식 (1) Bo_g = 3γR_e[cos θ]_m/(2g[R³ρ]_m) (R_e = 2R1R2/(R1+R2) · 두 질량 중 작은 쪽 · 작은 cos θ) 로 1–1 · 2–2 · 1–2 를 견줘 다른 쌍이 두 같은 쌍보다 크면 M (점착이 분리를 줄임) · 같은 쌍 하나라도 크면 E (점착이 분리를 키움) — 물 ≈1 vol% 로 크기만 다른 유리구 (반지름 0.4 / 0.75 mm) 는 섞이고 젖음만 다른 유리구 (θ ≈20° / 60°) 는 분리 (그림 2) · 상태도 축 = R1/R2 × cos θ1/cos θ2 (밀도비 판) · 경계식은 인쇄 없음 → 카드 유도 c = 2/(1+r) · (1+r)(ρ1/ρ2)r²/2 가 그림 1 벡터 22 마디와 넷째 자리까지 같다.
> · 우리 믹서 축 대응 [카드 추론]: 크기 인자 (2R\* → SE–AM_P / SE–SE 1.8 · AM_S 1.6) · 가벼운 쪽 무게 = 논지 §2-1 쌍 Bond 수와 **같은 꼴** · 다른 것은 혼합쌍 규칙 (min ↔ 기하평균) 하나 (F 절 2026-11-23 줄 · 판가름 수 0.111 / 0.309 / 0.556) · B2-U (Bo_SE–SE 21.2 · γ_AM/γ_SE 0.1) 의 SE/AM 부분계 = E 꼴 (SE–SE 21.2 > SE–AM_P 12.1) · B2-C = M 꼴 (38.2 > 21.2) · B1 = 여섯 쌍 모두 Bo < 1 [우리 산술 · O(1) 규약 차] · 공백 검사 = G1 반례 (섞임 ↔ 분리) · G2 반례 (접촉각 입력 · 정성) · G3 없음 (6–9 rpm 으로 전단을 뺌 · 벽은 실란) · G4 일부 (재료 축 상태도만).
> · ⛔ 넘지 말 것: 액체 다리 · mm 강체 구 · 준 2D · Fr 0.003–0.006 [카드 산술] · 점근 상태 · 이원 — 우리 건식 µm 3 상 · Fr 0.083 · 2 바퀴 판독에는 위계의 꼴과 정성 방향만 · 정량 지수 · 반복 없음 · 원문 안 어긋남 (R_e 를 'geometric mean' 이라 부름 · 그림 4 캡션 '작은 쪽이 더 무겁다' ↔ 본문 · 점 c '젖음비 0.56' ↔ θ 로 1.88 · 점선 경계 ≈2.1 ↔ 캡션 1.78 · 형광 색 표지가 그림 2 ↔ 3 에서 반대).

> 2026-11-23 추가 — `li2005_cohesive_mixing_phase_diagrams_bond_ratio_dem_validation` [Li05] (H. Li · J.J. McCarthy, *Phys. Rev. E* 71, 021305 (2005) · Li03 의 긴 판 · 실험 + 해석 + 3D DEM · 액체 다리 (물 ≈1 vol%) · mm 유리 / 아크릴 구 (반지름 0.25–1.0 mm) · 준 2D 드럼 (≈14 cm × 2 cm · 308 mL 반 채움 · 6–9 rpm · ≈30 바퀴 점근)) — **Bo 비 ℜ 로 상 경계를 인쇄하고 혼합 지표 변화의 부호로 검증**: 식 (7) 작은 쪽이 더 무거우면 M 없음 · 식 (8) M = (β³+β²)α/2 < λ < 2/(1+β) · 사진 빨강 / 초록 농도 표준편차 IS (식 9) 의 마름 → 젖음 변화 (식 10) 가 젖은 11 쌍 모두 예측 상의 부호 (E −1.5 … −54 % · M +4.6 … +44 % · 표 II) · 그림 6 = ℜ_i 가로축 (Pearson 평균 ℜ ↔ 변화 −0.91 [카드 산술]) · Hertz–Mindlin + Lian–Thornton 다리 (액량 = 가장 큰 입자 부피의 0.1 % · 강성 낮춤) 3D DEM 두 쌍 +23 ↔ +24 % · −29 ↔ −29 %.
> · 우리 믹서 축 대응 [카드 추론]: SE/AM_P · SE/AM_S 부분계 B-U = E (ℜ1 1.76 · 1.98 · 기하평균) · B-C = M (0.556 · 0.625) [우리 산술] · B1 ↔ B2 = 같은 ℜ (절대 Bo 만 다름 · F 절 같은 날 줄) · 검증 꼴 = 같은 처음 상태 · 점착만 다른 짝의 혼합 지표 변화 부호 → B2-U ↔ B2-C 판독 전 등록 후보 · 공백 검사 = G1 반례 (부호 정량까지) · G2 반례 (접촉각 입력) · G3 없음 (회전 · 점성 · 액량을 뺌) · G4 일부 (재료 축 · DEM 이전 · 크기비 0.25 까지).
> · ⛔ 넘지 말 것: 액체 다리 · mm · 준 2D · Fr 0.003–0.006 [카드 산술] · 점근 · 이원 — 부호만 옮긴다 (IS 비정규화 · 섞인 3a 도 0.16 · 분모가 세트마다 다름) · 반복 · 오차 없음 · DEM 세부 (입자 수 · 강성 값 · 드럼 크기) [미확인] · 그림 2 오른쪽은 밀도비 0.53 / 1.88 로 그려짐 (판 글자 0.53 · 캡션 0.56 / 1.78 · 본문 1.8) [판독].

> 2026-11-23 추가 — `figueroa2009_vdw_adhesion_mixing_segregation_bond_number_phase_diagram` [Fig09] (I. Figueroa · H. Li · J. McCarthy, *Powder Technol.* 195 (2009) 203–212 · Li03 · Li05 의 건식 vdW 판 · 해석 + DEM 만 (실험 없음) · JKR + Thornton–Ning 점착 탄소성 + Savkoor–Briggs / Thornton–Yin 접선 · 지름 28 입자 × 축 4 입자 (주기) 텀블러 · 5 rpm · 4 mm 가상 구 · E 30 MPa · Γ 0.2–1.6 J/m²) — **기하평균 결합 규칙의 ℜ 상태도 + 크기비 0.5 에서 이원 이론이 깨지는 방식**: 쌍별 Bo_vdw,ij = 2πΓ_ijR\*/((4/3)πg[R³ρ]_m) (식 22) · ℜ1 · ℜ2 (식 23–26) · 경계 식 (27)–(32) (그림 2: α 0.52 · 1 · 1.92 · αβ³ > 1 의 M 쐐기는 그림에만) · IS 결과 (표 2 · 3): b 0.34 → 0.25 (M) · h 0.19 → 0.39 (E) · β 0.5 기본 점착에서 c · g 반대 → Bo12 ≈30 에서 a 0.18 · d 0.28 · g 0.14 회복 · c 0.38 → 0.28 → 0.32 (작은 입자 군집이 덜 조밀해 바깥으로).
> · 우리 믹서 축 대응 [카드 추론]: 결합 규칙 = 우리 B 덱과 같다 → SE/AM_P · SE/AM_S 부분계 B-U = E (ℜ1 1.757 · 1.976) · B-C = M (0.556 · 0.625) 를 원전 규칙으로 분류 · 논지 §2-3 문턱 = 식 (32) 경계 · B2 의 SE 든 쌍 Bo 12.1–38.2 = 그들 시험 범위 (1.42–44.8) 안 · B1 (0.12–0.38) 은 아래 · 그들 벽 = 큰 입자 성질 (작은–벽 = 다른 종 쌍) 이라 점착 스냅숏 벽에 작은 입자가 붙음 [판독 · 원문 논의 없음] ↔ 우리 γ_W/γ_SE 0.00256 · 공백 검사 = G1 반례 (섞임 ↔ 분리 · 우리와 같은 산술) · G2 없음 (Γ 를 Bo 에 맞춰 고름) · G3 없음 (5 rpm 고정 · 전단은 Li & McCarthy 2006 = 후보 표 N-151 로 미룸) · G4 일부 (액체 다리 → vdW 로 틀 이전 · 재료 축만).
> · ⛔ 넘지 말 것: DEM 만 · 가상 4 mm 구 · Γ 는 재료값 아님 · 5 rpm (Fr ≈0.0016 [카드 산술]) · 이원 · 같은 부피 · IS 부호 한 번 (반복 · 오차 없음) · 원문 결론 'all cases' ↔ c (더 점착 0.32 < 비점착 0.38) · 인쇄 오기 (결합 규칙 · 식 (1) E\* 제곱 · 식 (16) ΔF · i 의 'Γ11 = Γ22' ↔ 표 · 그림 ϕ 0.75 · σ_y '0.3 [MPa]').

> 2026-11-23 추가 — `chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed` [Chaud06] (B. Chaudhuri · A. Mehrotra · F.J. Muzzio · M.S. Tomassone, *Powder Technol.* 165 (2006) 105–114 · DEM (Walton–Braun 이력 스프링 + Walton 증분 미끄럼 + **정사각 우물 = 접촉 중 상수 인력** · K = F_cohes/mg) · 3D 1 cm 슬랩 드럼 (본문 지름 9 cm ↔ 그림 축 반지름 0.09 m) · 2–3 mm 가상 구 · 실험 = Avicel PH101 영상 정성 대조 하나) — **점착 × 회전 속도 × 같은 · 다른 쌍 점착의 DEM (2006)**: 같은 크기 이원계 K 0 · 0.1 · 60 · 90 · 120 → 5 바퀴 ln I −2.93 · −3.06 · −2.09 · −1.43 · −0.77 [판독 · 벡터] ('K 0.1 이 빠름' 은 끝 값 하나 · 4.3 바퀴까지는 비점착이 앞섬) · K 120 에서 12.5 · 20 · 30 rpm = −0.70 · −0.76 · −0.85 (회전당 · ln I −0.5 까지 18.4 · 10.4 · 6.8 s) · 크기 1 : 1.5 이원계 (같은 부피) 에서 K_rr · K_rb · K_bb 를 따로 (모두 작은 입자 무게로) — K_bb 50 최적 · 150 = 섬 · 'K_rb 는 늘 혼합을 돕는다' 는 비점착 대비로만 (같은 K_bb 50 의 K_rb 0 짝 4.5 바퀴 I 0.091 이 K_rb 5–100 의 0.150–0.093 보다 낮다) · 'K_rr 중간 최적 5' 는 K_rr 0 짝과 구분 불가 [카드 판정].
> · 우리 믹서 축 대응 [카드 추론]: 같은 · 다른 쌍 점착을 따로 둔 DEM 의 원형 → 공백 검사 G1 일부 (쌍 대비로 혼합 ↔ 섬이 갈림은 선례 · 예측 규칙 · 결합 규칙 · 덮임 정량 없음) · G2 없음 · G3 일부 (빠른 회전 = 회전당 조금 나음 · '전단이 결합을 끊는다' 말뿐 · 최적 · 벽 부착 없음) · G4 없음 (저자 스스로 '최적 Bond 수는 규모 의존') · 이 논문 규약으로 옮긴 우리 B2-U = (K_SE–SE, K_SE–AM_P, K_AM_P–AM_P) ≈ (21.2, 12.1, 19.1) · B2-C ≈ (21.2, 38.2, 191) — **세 쌍을 모두 켠 비균일 런이 그들에게 없다** (우리 덱이 그 칸) · Fr 우리 0.0827 ↔ 그들 30 rpm 0.045 / 0.091 (본문 / 그림 반지름) · 13 비균일 런을 Li–McCarthy ℜ 로 옮기면 비점착 대비 부호 일치 6 · 반대 5 (모두 K_bb 50) · 경계 2 [카드 산술].
> · ⛔ 넘지 말 것: 상수 힘 점착 (크기 · 겹침 무관 · 거리 · 에너지 미기재) · 2–3 mm 가상 구 · 이원 · 5 바퀴 과도 (비균일 비점착은 3.5 바퀴 뒤 다시 분리) · 반복 · 오차 없음 · I = σ²/σ0² (σ_r 없음 · 칸 미상) · 회전은 K 120 하나 (비점착 회전 무관은 Sudah [10] 인용) · '모든 쌍 ÷ 작은 입자 무게' 정규화 (우리 크기비에서 큰–큰 쌍 1,750 배 부풀림) · 원문 안 어긋남 아홉 (드럼 크기 · 유리구 입경 / rpm · 그림 3 시간 · 식 (4) 'K_b' · 식 (3) 없음 · σ0² · 'four levels' · 'K_rb = 0' · 강성 하나).

> 2026-11-23 추가 — `li2006_cohesive_mixing_shear_cell_collision_number_phase_diagram` [Li06] (H. Li · J.J. McCarthy, *Powder Technol.* 164 (2006) 58–64 · Li03 · Li05 의 전단 판 · 실험 + 해석 (계산 없음) · 글리세롤 ≈1 vol% 액체 다리 · 소다석회 유리구 반지름 0.5–1.5 mm (ρ 2.5 · α 1) · 환형 전단 셀 (안 지름 12 · 바깥 21.6 cm · '2.2 cm gap' · 링 ≈2.0 kg 정압 · 0.18 rps ≈ 0.1 m/s ≈ 10 s⁻¹) · 30–60 분 점근) — **흐름 세기가 상태도를 바꾼다 · 느리게 저으면 더 섞이는 쌍**: 무게 대신 Bagnold 충돌력으로 나눈 충돌 수 Co = 2πγR_e(cos θ)_min/(π(ρR⁴)_e κ²(du/dy)²) (식 3 · (ρR⁴)_e = '무게 ÷ 충돌력' 이 작은 쪽 · 유도 미인쇄) · ℜ = Co_ii/Co_12 의 M = 2αβ³/(αβ³+1) < λ < 2/(1+β) (식 12) · 동적 상태도 (그림 2) 는 정적보다 M 이 좁다 · 젖음 9 쌍 (0.18 rps) 의 IS 변화 부호 = 표 2 ℜ 의 상 (E −3.1 … −32 % · M +6.8 … +15.2 %) · 크기비 0.33 · 같은 젖음 6c −6.54 % → 0.02 rps (≈2 h) 6e +10.47 %.
> · 우리 믹서 축 대응 [카드 추론]: rpm 축의 원형 = Co/Bo_g = W/F_Bg ∝ 1/(Rκ²γ̇²) 로 영역을 고르는 스위치 (회전 1/9 → Co ×81 [카드 산술]) · 우리 SE/AM 부분계 (β 0.111 · 0.25) 는 동적 이론에서 M 이 없다 (B-U · B-C 모두 E) ↔ 정적 (B-U E · B-C M) [우리 산술] · 우리 B1 (Bo < 1) 은 세 극한 밖 · B2 SE–SE 는 Co < 1 (충돌 우세) 쪽일 수 있다 [우리 산술 · 다른 카드] · 공백 검사 = G1 반례 (섞임 ↔ 분리 · 전단까지) · G2 반례 (접촉각 입력 · 한정) · G3 일부 (회전 방향의 입자 힘 비 설명 + 한 쌍 · 최적 · 맞교환 없음) · G4 일부 (영역 선택만 · 연속 지도 · 재료 이전 없음) · 같은 해 건식 드럼 DEM [Chaud06] 의 '빠른 회전이 낫다' 와는 영역이 다르다.
> · ⛔ 넘지 말 것: 액체 다리 · mm · 전단 셀 · 이원 · α 1 · 회전 두 개 · κ · γ 미인쇄 (Co 크기 미계산) · '느린 전단이 더 섞임' = 한 쌍 · 한 번 · 마름 대조는 0.18 rps · 시간 2 h ↔ 30–60 분 (링 144 ↔ 324–648 바퀴 [카드 산술]) · IS 비정규화 · 반복 = 4c 둘 (반 범위 ±1.2 %p [판독 · 카드 산술]) · 원문 안 어긋남 (그림 2 동적 아래 경계 = 정적 식 · 4d 표 1 'E' ↔ 본문 M · 표 2 'd' 행 ℜ2 셋 · 6d −32 % ↔ IS 로 −7.33 % · 셀 간격 2.2 ↔ 지름으로 4.8 cm · 그림 2 캡션 6e ↔ 6c).
> 2026-11-24 추가 — `jones2008_cohesive_adhesive_balance_carrier_dpi_performance_slightly_cohesive_optimum` [Jones08] (M.D. Jones 외 10 인 · Univ. of Bath + GSK, *Eur. J. Pharm. Biopharm.* 69 (2008) 496–507 · 실험만 (계산 0) · 약물 4 × 담체 4 = **16 이원 제형** · 1.5 wt% · 63–90 µm 체질 담체 · Turbula 46 rpm 40 min · ACI 60 l/min 4 s · n = 3 · CAB 는 **짝 논문 [29] 에서 같은 배치로 잰 값** (이 논문은 AFM 지형만)): **CAB = 응집 ÷ 접착** (> 1 = 약물이 자기끼리 더 붙는다 · Begat II 의 Λ 와 역수 · 범위 0.22–2.39 · 16 중 9 개가 0.8–1.2) → 담체별 FPD 최대가 **CAB 1.12 · 1.16 · 1.12 · 1.07** (ery · lac · man · tre) [인쇄 p.9] · 약물별로 묶으면 관계 없음 · **함량 균일도 ↔ CAB 무관** [인쇄 p.7] · 기전 = 접착이 약해 떼기 쉬움 + 큰 약물 덩어리가 기류에서 더 잘 깨짐 (항력 ∝ Φ² · 충돌 ∝ Φ³) · 너무 응집이면 안 깨짐 [인쇄 p.10–11].
> · 우리 믹서 축 대응 [카드 산술 · 추론]: CAB 는 평판 비라 **구–구 비 = 기하 인자 ÷ CAB** 로 환산된다 — 이 논문 계의 기하 인자 1.94–1.96 (담체 : 약물 34–51 배) 이므로 인쇄 최적 (CAB 1.07–1.16) 은 **접착이 아직 1.68–1.83 배 우세한 지점** · 우리 문턱 (구–구 비 1 ⇔ CAB 1.8 (AM_P) · 1.6 (AM_S) ⇔ γ_A/γ_S 0.31 · 0.39) 을 넘은 점은 16 중 lactose–SX (2.39) 하나뿐이고 그 FPD 는 최적의 49 % · 우리 덱의 CAB 등가 = √(γ_SE/γ_AM) → **B-C (코팅) 1.00 = 최적 창의 바로 왼쪽 · B-U (비코팅) 3.16 = 범위 밖 (더 응집 쪽)** ⇒ 논지 P2 와 방향은 같되 '대비 0 = 최선' 은 자명하지 않다 (비단조 가능성을 결과 전에 적는다) · ★ 설계로 가져올 것 = ① 기준 결정면 하나로 CAB 가 ≈ 2.2 배 (Fig. 5 budesonide {002} ↔ {102} [판독]) → 우리 SE 응집 기준 표면 고정 · 보고 ② AFM 시료와 믹싱 · 압밀 시료를 **같은 배치** ③ 교락 변수 (입도 · 모양 · 거칠기 · 유동성) 를 전부 재서 같이 싣기 ④ '묶는 축' (담체별 ↔ 약물별) 을 결과 전에 정하기 ⑤ **일부러 저전단** (에너지를 많이 넣으면 점착 대비의 흔적이 지워진다 [인쇄 p.7]) → 우리 고 rpm 팔에서 효과가 안 보이면 '에너지가 지웠다' 는 반대 가설을 함께.
> · ⛔ 넘지 말 것: 의약 분말 (유기 결정 + 당 담체) · 1.5 wt% · 기류 분산 기전 (우리 300 MPa 압밀엔 항력이 없다) · 25 °C / 35–44 % RH (모세관 항) · **CAB 를 이 논문이 재지 않았다** (ref [29] · 측정 조건 · 탐침 수 · 하중 · 기준면 전부 [미확인]) · '최적' = 담체당 **네 점의 arg max** (맞춤 · 보간 · 신뢰구간 없음) · 응집 쪽 하강 가지는 전체 **3 점** 이고 mannitol 의 1.12 → 1.18 은 CAB 측정 SD (±0.06 · ±0.07) 안 [카드 산술] · 담체 패널의 네 점은 **네 약물** 이라 약물 고유 성능이 축에 실린다 (lactose 최적은 FFD 115 µg 한 점) · 담체 사이 성능 차는 CAB 밖 (미분 함량 — 그래도 순위 상관 ρ ≈ 0.2 · n = 4 [카드 산술]) · FPD · FPF 숫자는 본문 · 표에 없다 (그림만 → 이 카드 [판독] · 인쇄 순위 8 개는 재현) · Fig. 5 세로 점선 (판독 1.00 · 1.28) ↔ 캡션의 '이 연구 최적 (1.07–1.16)' 어긋남 · CAB ↔ 성능 통계 (상관 · 회귀) 없음.
> 2026-11-24 추가 — `capece2015_multicomponent_granular_bond_number_cohesive_blend_flow_function` [Cap15] (M. Capece · R. Ho · J. Strong · P. Gao · AbbVie, *Powder Technol.* 286 (2015) 561–571 · 실험 + 반경험 모형 (계산 0) · APAP + MCC 4 등급 + 전분 · R972 1 % w/w 나노 건식 코팅 · LabRAM 75 g · 60 Hz · 10 min 한 조건 · Schulze 환형 전단 예압 1 kPa · RH 33 % · IGC γ_d (Schultz · 30 °C · RH 32 %)) — **혼합물 (다성분) Bond 수의 원전**: 단일 분말 Bo (식 1 Rumpf 다돌기 · 돌기 200 nm 가정 · 식 4 A = 24πD0²γ_d · d32 · 구) → ff_c = 15.7·Bo^−0.27 (Bo > 1 · 8 점 · 카드 재현 15.702 · 0.2724 · R² 0.982) · Bo_Mix = (ΣΣ f_SA,i f_SA,j / Bo_ij)^−1 (식 8 · 14) · 혼합쌍 = A 기하평균 · d_p · d_asp · W 조화평균 (식 10–13) · f_SA = d32 기하 면적 (식 미인쇄 · 카드 역산) → 이원 AAD 0.40 · 코팅 이원 0.99 · 전분 이원 0.16 · 삼원 0.34 · 코팅 삼원 1.01 · 전분 삼원 0.13 · 오원 2.95 ↔ 2.57 · 맞춤 밖 전분 4.66 ↔ 5.35 [인쇄] · 크기 차 큰 혼합 (APAP 9 µm 10 % + PH 200 123 µm) 의 ff_c 13.05 → 8.86 급락을 표면적 가중이 낸다 [판독].
> · 우리 믹서 축 대응 [카드 산술 · 추론]: 결합 규칙 (기하평균) 은 우리 덱과 같고 쌍 무게 · 힘 법칙은 다르다 (F 절 같은 날 줄) · 우리 조성 (덱 80 : 18 · P : S 7 : 3 → AM_P 57 · AM_S 24 · SE 18 wt%) 의 무작위 접촉 확률 = SE–SE 0.608 · SE–AM 0.344 · AM–AM 0.049 → '무작위 대비 SE 군집' 관측량의 분모 후보 · Bo_Mix 는 조화평균이라 AM–AM 이 1/Bo_Mix 의 95–99 % (U · C · 돌기 200 nm 규약) · 코팅 (γ_AM ↑) 은 이 지표로 Bo_Mix ×9.5 = '덜 흐른다' (분산과 다른 축) · 실입자 SE Bo ≈ 1.6–2.6 × 10⁶ (γ_d 30–50 mJ/m² 가정) ↔ 덱 Bo_code 0.21 · 21 (parcel 설계값 · 섞지 않는다) · 공백 검사 = G1 없음 (혼합 상태 가정) · G2 일부 (반례 — 결과 = 혼합물 흐름) · G3 없음 (진동 한 조건) · G4 일부 (α β 가 맞춤 밖 전분 1 종으로 옮겨 감 · 제약 부형제 안).
> · ⛔ 넘지 말 것: 제약 분체 8.8–122.5 µm · 공기 · RH 33 % · 1 kPa 흐름 시험 (압밀 · 탈압 없음) · 돌기 200 nm · 구 · d32 는 가정 · γ_d 셋만 이 논문 측정 (나머지 셋 + 코팅값 = Huang [26]) · α β = 8 점 맞춤 · 통계 = AAD 하나 (상관 · 사전 등록 없음) · 혼합 상태 · 분리 · 덮임은 예측 대상이 아니다 · 코팅 분체 ↔ 비코팅 분체 혼합 팔 없음 (R972 이동 우려 · p.9) · 원문 안 어긋남 (표 3 AAD · 'Fig. 1' ↔ Fig. 2 · 그림 3 PH 200 판 α 15.6 · 코팅 PH 101 이 맞춤에 들어 있음).
> 2026-11-24 추가 — `egermann1980_ordered_vs_random_adhesion_pseudorandom_mixture_homogeneity` [Eger80] (H. Egermann (Innsbruck), *Powder Technol.* 27 (1980) 203–206 · Part I · 이론 (통계 산술) 만 · 실험 · 그림 · 표 0 · 제약 분체 가상 예) — **'정렬 혼합' (Hersey 1975) 을 반박한 원 결과**: 단분산 미분 (약물 · 소수 성분) 이 단분산 운반체에 완전 · 단입자로 붙되 운반체당 개수가 무작위 (Poisson) 면 ('random adhesion') C_unit = 100√(1/n₁) (식 3) · C_dose = C_unit/√n₂ = 100√(1/n) (식 4–6) = 무작위 혼합 C_R (식 2) → 'pseudorandom mixture' [25] · Hersey 계 (1 % · 5 µm / 500 µm · 밀도 6/π 가정) 에서 한 단위 0.1265 mg CV 1 % · 100 단위 정제 12.65 mg 0.1 % = 같은 10⁶ 개 무작위 혼합 0.1 % [인쇄 p.205 · 단위 무게 재계산 0.12625 mg] · 정렬 부착 (같은 수) → CV 0 [13] · *"it is not adhesion per se … but only ordered adhesion"* · 기전 미확립 (1980 · 예외 가능성은 남김) · 실제 표면 결 · 에너지 불균일 [20, 21] · 활택제가 운반체 오목에 모임 [22] = 무작위 부착 쪽 근거.
> · 우리 믹서 축 대응 [카드 산술 · 추론]: 논지 P2 (코팅 = 분산) 의 최선 = M ≈ 1 (무작위 수준) — '무작위보다 고름 (M > 1)' 은 정렬 부착 기전이 있어야 · 이 논문의 전제 (미분이 다 붙음) ↔ B1 개발 판독 '어느 한 AM 과 순간 접촉한 SE' 7.7–8.6 % (N0 · U · C) [우리 · 개발 판독] → 지금 침대는 '완전 부착' 과 멀고 평균 M 0.84–0.97 = 원문 · 1983 말로 '불완전' 쪽 · 덱 대비 (논지 §2-3 식 1.8√(γ_A/γ_S)): U (γ_AM/γ_SE 0.1) 0.57 < 1 · C (1) 1.8 → 원문의 출발점 ('다 붙음') 은 C 쪽에서만 · 포화 근처의 무작위 부착은 Poisson 아래 (자리 배제: 분산 n₁(1 − φ) · 우리 조성 φ 0.70–0.88 이면 σ²/σ_R² 0.12–0.30 — 모든 SE 가 단층에 붙는다고 둔 극단 [카드 산술 · 원문 밖 모형]) = Hersey '포화 → 같은 단위체' 와 Egermann 'Poisson' 이 갈리는 곳 · 칸 M 은 굵은 AM 개수 요동이 지배 (원문 p.203 [9] *"governed by the coarsest powder fractions"* 와 같은 방향) → SE 배분은 M 보다 접촉 기반 (s1 · AM 당 SE 수) 으로 · 공백 검사 = G1 없음 (대비 변수 없음 · 완전 부착 가정) · G2 없음 · G3 없음 · G4 없음.
> · ⛔ 넘지 말 것: 4 쪽 통계 산술 (실험 · 계산 0) · 소수 성분 (1 %) Poisson · 단분산 두 성분 · 시료 = 단위 수 고정 (정제) → 다수 성분 (우리 SE 18 wt%) · 다분산 (AM_P · AM_S) · 부피 칸 시료로는 정의 대응 뒤에만 · '정렬 → CV 0' 은 Hersey [13] · '정렬 = 시료 크기 무관' 은 Yeung–Hersey [26] 의 결과를 옮긴 것 · 'interactive' 낱말 없음 · 입도 분포 = 후속 편 (서지 [미확인]) · 예 산술 0.1265 mg (재계산 0.12625) · 12.65 mg (12.625).
> 2026-11-24 추가 — `khakhar1999_chaotic_mixing_granular_2d_tumbling_mixers_flowing_layer` [Khak99] (D.V. Khakhar · J.J. McCarthy · J.F. Gilchrist · J.M. Ottino, *Chaos* 9 (1999) 195–205 · 연속체 기구학 (강체 회전 바닥 + 단순 전단 흐름층) + 백색 잡음 충돌 확산 · 준 2D 반 채움 실험 (유리구 0.8 · 2.0 mm · 두께 6 mm · Fr 1.6–6.2 × 10⁻⁴) · 비점착 같은 입자 · DEM 없음) — **드럼 흐름층 기구학의 원전 + Nase 2001 'δ/R_t ≈ 0.03' 의 실제 자리**: 반 채움이면 층 중간 유량 Q0 = ωL²/2 · u = ωL²/(2δ0) (식 5–6 = Nase 식 33) · δ0/L = k (기하 상사) · 원형 = 정상 흐름 (이류만으로 나쁜 섞임 · 둘레 선형) · 타원 · 정사각 = 반 바퀴 주기 → 혼돈 이류 (둘레 e 배 4.4 · 2.1 바퀴 [판독 · 카드 산술]) · Savage 확산 (f ≈ 0.025) 을 더한 모형이 맞춤 0 으로 실험 IS 를 따라감 (평균 차 0.011 [판독]) · Pe = 20k³(L/d)² (실험 ≈100 · 큰 믹서일수록 혼돈 이류 지배) — k 의 실측 = 그림 4 두 직선 기울기 0.024 · 0.036 (평균 0.0300) · 점별 δ0/L 0.030–0.069 · 직선은 본문 말 (가속도별) 과 달리 입경별 최소제곱선 [카드 산술] · '0.03' 은 인쇄 없음.
> · 우리 믹서 축 대응 [카드 산술 · 추론]: 우리 드럼 (39 각형 · 반 길이 변동 0.32 % = 이 틀에서 원형 · 채움 ≈30 % · 76.7 rpm · Fr 0.0827 = 그림 4 의 133–517 배 · 2 바퀴) 은 혼돈 이류가 없고 충돌 확산 + 채움 ≠ 반의 기하 성분이 섞는다 · k ≳ 0.1 추정 (질량 보존) → Pe (SE parcel) 3–124 · 회전당 결과는 비점착이면 rpm 과 무관 (k(Fr) · D̄ 로만) → rpm 팔은 같은 rpm 의 비점착 짝 + 덤프 k 측정을 붙인다 · IS → Lacey M ≈ 1 − (IS/IS₀)² (σ_r 무시) · 작은 원 (Pe 10²) 2 바퀴 M ≈ 0.18 ↔ 우리 B1 2 바퀴 0.84–0.97 [우리 · 개발 판독] = 우리 드럼이 회전당 훨씬 빨리 섞임 (원인 미분해) · CGF 151.4 는 Pe 를 ≈2 × 10⁴ 배 낮춘다 (같은 드럼 · 점착 무시).
> · ⛔ 넘지 말 것: 비점착 같은 유리구 · 반 채움 · 준 2D 6 mm (2.0 mm 면 3 입경) · Fr 10⁻⁴ · rpm · 용기 크기 · 혼합 계산의 k · 입자 수 · 칸 크기 미기재 · Fr 정의 두 판 (서론 ωL²/g ↔ 그림 4 ω²L/g) · IS 를 'normalized' 라 부르나 정규화 안 한 σ → '0.03' 을 우리 3D 드럼 Co 에 그대로 쓰지 않는다 · G1–G4 전부 '없음' (점착 · 분리 · rpm 최적 · 상태도 0).
> 2026-12-01 추가 — `khakhar1997_radial_segregation_granular_mixtures_rotating_cylinders` [Khak97] (D.V. Khakhar · J.J. McCarthy · J.M. Ottino, *Phys. Fluids* 9 (1997) 3600–3614 · 경사층 hard-sphere MC + 3D 입자 동역학 + 드럼 단면 연속체 · Lagrangian 계산 + 짧은 드럼 실험 · 비점착 · 거의 같은 크기 강구 / 유리구 · [Khak99] 의 앞 논문) — **비점착은 '무분리' 조건이 아니다 (밀도만 달라도 코어가 생긴다)**: 흐름층에서 무거운 입자가 조금씩 내려가고 바닥이 강체처럼 돌아 다시 층에 공급 → 한 번 통과의 작은 이동이 여러 바퀴 뒤 큰 반경 분리 · 강구 개수분율 0.50 · 반 채움 실험에서 흐름층 포함 강구 분율 x/L ≈0.20 에서 ≈0.79 · 0.95 에서 ≈0.02 [판독 그림 14 · 동심 껍질 채취] · 분리 세기 γ_s = β(1 − ρ̄)/R̄ (계산에서 5 = 약한 기울기 · 100 = 거의 분리 · 실험 계 68 은 유도값 · β 2 는 맞춤) [인쇄 식 (26) · p.11–13] · 무작위로 섞어 시작한 계산은 1 바퀴에 코어가 보이고 ≈6 바퀴에 정상 분포 [인쇄 그림 10–11] · 좌우로 나눠 시작하면 잠깐 가장 잘 섞였다가 (실험 I_s 최소 ≈0.28 · ≈1.5 바퀴 [판독 그림 16]) 다시 분리.
> · 우리 믹서 축 대응 [카드 추론]: 비점착 대조 팔 (E0 · `chaudhuri2006_…` 카드 §7) 과 B1 (모든 쌍 Bo < 1) 의 '무분리' 판정에 이 논문을 **양성 대조**로 둔다 — 분리가 있다면 어디서 (반경 · 코어) 어느 성분이 늘어야 하는지 정하고 그 방향의 부호 있는 분율 프로파일과 국소 분산의 시간 이력을 같이 본다 · '무분리' 는 검출 한계가 있는 문장으로 쓴다 (예상 방향 · 구간 경계 · 최소 구간 입자 수 · 관측 시점을 결과 전에 정하고, 같은 조성 · 구간 입자 수의 무작위 라벨 대조가 주는 변동 폭을 문턱으로) · 우리 판독은 2 바퀴 ([Khak99] 줄) = 이 논문 무작위 시작 계산의 정상 (≈6 바퀴) 전이고, 갈라 놓고 시작했다면 일시 최적 뒤 재분리 구간과 겹칠 수 있다 → 2 바퀴 M 하나를 '분리 없음' 근거로 쓰지 않는다 · 우리 AM / SE 는 밀도와 크기가 함께 다르다 (이 논문은 밀도만).
> · ⛔ 넘지 말 것: 비점착 · 거의 같은 크기 · 밀도만 다름 · 반 채움 드럼 (드럼식 표면류 · 고정층 재순환이 없는 장치에 속도 · 코어 형상 · 회전 수를 옮길 근거 없음) · γ_s 5 는 분리 개시의 보편 임계가 아니다 (그때도 곡선이 평평하지 않다) · '≈6 바퀴' 는 특정 무작위 초기 조건의 계산값 · 점착 세기 · 크기비를 따로 바꾼 실험 없음 · β · D̄ · γ_s 는 독립 물성 셋이 아니다.
> 2026-11-24 추가 — `liu2013_wet_cohesive_particles_transverse_mixing_rotating_drum_circulation_period` [Liu13] (P.Y. Liu · R.Y. Yang · A.B. Yu, *Chem. Eng. Sci.* 86 (2013) 99–107 · UNSW in-house DEM (Hertz + 비선형 감쇠 · 구름 μ_r 10⁻³ · 정적 액교 모세관력 Rabinovich–Lambert · S_min 5 µm · 다리 액량 몫 5 % = 2011 년 실험 흐름에 맞춘 값) · 3D 드럼 70 × 26 mm · 1.3 mm 같은 구 15,000–47,000 (색만 다름) · 좌우 처음 배치 · 이 논문 안 실험 0) — **균일 점착 × 회전 속도 × 충전율의 드럼 DEM 선례**: γ 0 → 0.093 N/m (원문 'Bond 수 0–약 7' · 정의 미인쇄 · Nase 식 26 이면 0–13.5 [카드 산술]) 에 회전당 혼합 속도 k (M = M∞ erf(kt) · 지수 꼴보다 잘 맞음) 가 0.410 → 0.236 rev⁻¹ (−42 % · 40 % · 15 rpm [판독]) 로 단조 감소 · 회전당 k 는 마른 입자만 5 → 35 rpm (Fr 0.001 → 0.048) 에 −18 % · 젖은 입자는 평평 (저자 제안 = 마름은 드럼에 미끄러지고 점착은 미끄럼을 줄인다 · 자료 없음) · 충전 > 50 % 에서 급락 · 마른 입자만 64 % 최저 (k 0.058 · M(10 바퀴) 0.52 [판독]) · 60–70 % 에서만 점착이 도움 = 순환 주기 표준편차의 최소와 맞음 · Ding 2002 확장 모형 (식 7 · A.1–A.10) 을 이 카드가 다시 풀면 그 최소 = 흐름층 가장 깊은 점이 드럼 중심을 막 지난 자리 (비혼합 핵 시작 f_d 0.641 · 0.686 바로 뒤) · 인쇄 A.10 의 1/Q 정규화는 그림 12b 와 안 맞고 전체 유량 π 로 나누면 맞음 [카드 산술].
> · 우리 믹서 축 대응 [카드 산술 · 추론]: 충전율 정의 (정지 충전 밀도 0.6 의 겉보기 부피 ÷ 드럼) 가 우리 덱과 같고 우리 0.29–0.30 = 이 논문 최저 칸 (30 % · 모든 계열 M∞ ≈ 1 · f_d ≤ 0.5 면 모형에 비혼합 핵 없음) · Fr 0.0827 = 이 논문 최대 (0.048) 의 1.7 배 · 젖은 조건 Co·λ² 59–1.3 × 10⁴ (Nase 식 29 · 34 꼴 · 층 두께 8d) ↔ B2-U SE–SE 0.04–58 · B1-U ≤ 0.58 (k 에 따라 · Khak99 줄) → 이 논문의 젖음은 우리보다 점착 지배 쪽 · B1-U → B2-U (모든 쌍 ×100 · 대비 고정) = 이 논문 그림 5b 와 같은 꼴 → '회전당 k ↓' 는 방향만 결과 전 대조 항목 · rpm 팔 Fr 0.0088 · 0.048 (이 논문 조건) = 우리 드럼 25.0 · 58.4 rpm · 2 바퀴 ≈77 · 33 시간 (B1-U 25.13 h 통째 비례 · 25 rpm 은 48 h 상한 초과) · 기대 효과 (마름 환산 2 바퀴 ΔM ≈ −0.09) ≈ B1 프레임 간 SD (0.06–0.09) → 시드 · 프레임 반복 먼저 · rpm 팔은 회전당 · 시간당 k 를 같이 보고 · 순환 주기 ⟨T⟩ · σ(T) · 반지름 변위 Δr 를 덤프에서 낸다.
> · ⛔ 넘지 말 것: 계산만 · 이원 같은 입자 (점착 대비 0 · 분리 · 덮임 없음) · 액교 (모든 쌍 · 벽 같은 γ · 벽 최대 힘 = 입자–입자의 2 배) · mm 단분산 · Fr ≤ 0.05 · 좌우 처음 배치 · 10 바퀴 맞춤 · 반복 · 오차 없음 · rpm 3 점 (40 % 만) · 충전 7 점 (15 rpm 만) · Bond 수 정의 미인쇄 · Lacey 분모 = 이론 무작위 분산 (우리 = E0 기준) → 크기 · 문턱 전이 금지 · G1 · G2 없음 · G3 · G4 일부.
> 2026-11-24 추가 — `mellmann2001_transverse_bed_motion_rotating_cylinders_slumping_rolling_cascading_froude` [Mell01] (J. Mellmann, *Powder Technol.* 118 (2001) 251–270 · PII S0032-5910(00)00402-2 · 해석 힘 · 모멘트 모형 (2D 단위 깊이) + 전이 관찰 실험 둘 (유리 원통 4.6 × 0.3 m · 규사 0.27 mm 미끄럼 ↔ 폭포 / 유리 앞판 드럼 D 200–500 mm · 규사 0.24–1.0 mm 구름 ↔ 폭포) + 문헌 자료 (Henein 1983 · Watanabe 1999 DEM 볼 밀 · 볼 밀 관행) · 자유유동 단분산 · 무배플 · 시뮬레이션 0) — **회전 드럼 가로 운동 일곱 꼴과 전이 기준식 · Bed Behavior Diagram**: 표 1 (방향 잡이 값) 미끄럼 0 < Fr < 10⁻⁴ · 무너짐 10⁻⁵–10⁻³ (f < 0.1) · 구름 10⁻⁴–10⁻² · 폭포 10⁻³–10⁻¹ (셋 다 '혼합' · 혼합 드럼) · 던짐 0.1–1 ('분쇄' · 볼 밀) · 원심 ≥ 1 · 경계식 = 식 23 (μ_W,c · 충전율이 주 · 실험 f_c 0.04–0.06 ↔ Jenike μ_W 0.47 로 계산 0.054) · 식 38 (Θ0 1° 오차에 Fr 3–6 배) · 식 39 (Fr·D/d ≈ 2 · 저자 측정 f 0.05–0.26 에서 가운데 1.70 → 0.37 · 앞판 0.84 → 0.091 [판독] · *"The cylinder diameter had no influence."*) · 식 45 · 48 (낮은 충전 1/μ_W · 높은 충전 sin(Θ+ε−90°) · 볼 밀 Fr 0.42–0.56) · 식 52 (원심 1/sin(φ_i+ε−90°)) · BBD 세 재료 (자갈 3.0 · 석회석 1.5 · 모래 0.5 mm · μ_W 0.675 공통) f 0.30 에서 무너짐 ↔ 구름 3.3 × 10⁻⁴ · 5.9 × 10⁻⁵ · 1.7 × 10⁻⁵ · 구름 ↔ 폭포 0.015 · 0.0076 · 0.0025 · 폭포 ↔ 던짐 0.33 · 0.31 · 0.25 [판독 · 식 재계산과 2–6 %] · 규모 늘림 기준 = Fr · f · μ_W · φ_i · Θ · Θ0 · d/D (길이 · 기울기 무관 → 회분 수평 드럼으로 연구 가능).
> · 우리 믹서 축 대응 [카드 산술 · 추론]: 우리 드럼 (39 각형 · R 12.583 mm · L/D 0.20 · 끝판 회전 · 충전 0.28–0.32 · 76.7 rpm · Fr 0.0827 = n/n_c 0.29) 은 표 1 폭포 띠 안 · 구름 ↔ 폭포 = 식 39 (SE · AM_S · AM_P parcel 0.012 · 0.048 · 0.108 · 부피 평균 d 0.058 → 우리 6.9 · 1.7 · 0.76 · 1.4 배) / 원문 측정 (가운데 0.371 d/D → 4–37 배 위) · 폭포 ↔ 던짐 = 식 48 (Θ 25–40° → 0.111–0.364 · 던짐이 되려면 Θ < 23.4° (f 0.30)) · 미끄럼 μ_W,c 0.235–0.357 (덱 입자–벽 μ_s 0.9 · 유효 층/벽 μ 는 덤프로) · 무너짐은 Θ0 − Θ ≳ 21° 만 ⇒ **폭포 꼴** · 다각형 면 깊이 0.041 mm (= 0.27 d_SE) = 벽 거칠기 정도 · L/D 0.20 (원문 가운데 흐름은 L/D > 0.3) · 끝판 접촉 면적 (298 mm²) 이 원통 벽 (158 mm²) 보다 커서 앞판 값 (폭포가 더 낮은 Fr 에서) 이 더 가까울 수 있다 · 정본 드럼 카드를 같은 지도에 놓으면 Khak99 (Fr 1.6–6.2 × 10⁻⁴) = 구름 · Liu13 15 rpm (0.0088) = 식 39 로는 구름 · 원문 측정으로는 폭포 · Jarray19 25 rpm (0.042) = 폭포 ('cascading regime' 과 맞음) · Chaud06 = 드럼 지름 두 판에 따라 구름 ~ 폭포 · rpm 축 제안 Fr 0.0088 (25.0 rpm · 경계 걸침 · 2 바퀴 ≈77 h) · 0.0827 (창 안) · 0.13 (96.1 rpm · Θ ≥ 26.1° 면 같은 꼴) · 0.30 (146.0 rpm · Θ < 36.1° 면 던짐 · ≈13 h).
> · ⛔ 넘지 말 것: 자유유동 단분산 · 무배플 원통 한정 (점착 · 점착 대비 · 다분산 · 다각형 · 짧은 드럼 · 회전 끝판 = 범위 밖 → 우리 꼴 판정은 외삽 · 덤프 측정 전) · 표 1 = 방향 잡이 값 · 모형 = 2D 단위 깊이 · 정수압 벽 압력 (Janssen 대비 ≈12 % 높음) · 식 39 = 경험식 (모형 없음 · 큰 규모 검증 없음 · 측정과 1.2–22 배) · BBD 의 D · φ_i 미기재 (판독 역산 D ≈ 0.40 m) · 모래 아래 패널 = Θ ≈ 37.5° 꼴 [판독] · 식 14 의 ρ_g · 반복 · 오차 없음 · 저자 측정은 두 전이뿐 · 꼴 경계의 크기 · 문턱 전이 금지 (옮길 것 = 판정 틀 · '경계는 Fr 하나가 아니다' · 측정할 흐름 물성 목록) · G1 · G2 없음 (G2 는 '따로 잰 흐름 물성 → 꼴 사전 예측' 방법 꼴만) · G3 · G4 일부.
> 2026-11-24 추가 — `chen2004_mechanofusion_dry_coating_dem_2d_host_scraper_inner_piece_collision_frequency` [Chen04] (W. Chen · R.N. Dave · R. Pfeffer · O. Walton, *Powder Technol.* 146 (2004) 121–136 · 2D 소프트 구 DEM (Walton–Braun 부분 걸쇠 스프링 K1 20,000 N/m · e 0.85 + 증분 미끄럼 마찰 · 점착 없음) · 메카노퓨전 챔버 25 mm · 안쪽 원통 10 mm · 틈 1.6 mm · 긁개 = 고정 입자 · host 1500 개 (r 0.2 mm · 1.20 g/cm³) · 1000–4000 rpm · 3D 점검 둘) — **긁개가 원심 벽 층을 깨 운동 세기 지표 2.37 배 · 법선 충돌 속도 1.96 배 (그림 8 · 16 판독) · 안쪽 조각 힘 ∝ ω^1.98 (본문 최적 맞춤 1.97 · Yokoyama 실험과 같은 꼴 — 단 재수록 그림 기울기 1.70 [판독] ↔ 본문 2.1) · 입자당 충돌 1.5 × 10⁴ /s (안쪽 조각 · 입력 영역 · 표 2) · 연화 강성 = 순간 힘 · 접촉 시간은 정성 값 (p.133)**.
> · 우리 믹서 축 대응 [카드 산술 · 추론]: 챔버 지름 25 mm ≈ 우리 드럼 25.2 mm 이나 2000 rpm = 우리 76.7 rpm 의 26 배 · ω²R/g 55.9 ↔ 0.0827 (676 배) = 원심 꼴 ↔ 폭포 꼴 (다른 운동 체제) / 판독 틀 (기능 영역 × 입자당 충돌 빈도 · 챔버 ω 를 뺀 회전 에너지 · 칸 너비 ≥ 최대 입경 · 장시간 평균 힘) 은 코팅 과정 DEM (Q3) 에 옮길 수 있다 / 우리 덱 (CGF 151.4) 을 MF 꼴 (안쪽 원통 + 긁개) 로 돌리면 2000 rpm 1 s ≈ 14 h (틈 1.6 mm = AM_P parcel 1.2 개) · 틈/AM_P 를 4 로 맞추면 (CGF 44.4 · 4.0 × 10⁶ 개) 0.1 s ≈ 186 h [카드 산술 · B1-U 25.1 h 비례] / B2-U 물성 Hertz 에서 겹침 1 % = 상대 법선 속도 1.17–1.52 m/s (벽 속도 2.62 m/s 충돌이면 1.5–1.9 % · 1 % 계약 밖) [카드 산술].
> · ⛔ 넘지 말 것: 2D · 점착 없음 · host 단분산 한 종 · 게스트 · 막 형성 0 · 재료 이름 없음 · 축소 장치 (틈 0.8–1.6 ↔ 실제 2–5 mm) · 연화 강성 (힘 크기 정성) · 실험 대조 = 지수 꼴만 (크기 대조 없음) · 반복 · 오차 없음 · 원문 안 어긋남 (그림 17 범례 · 그림 9 단위 · 2D/3D 강체 벽 +16.7 % ↔ '약 10 %' · 2.1 ↔ 1.70) → 막 형성 · 점착 대비 · rpm 최적은 이 논문에서 가져오지 않는다 · 공백 검사 G1 · G2 · G4 없음 · G3 일부 (벽 부착 ↔ 충돌 세기의 입자 수준 대조 = 원심 · 무점착 · 긁개 유무 · rpm 최적 없음).
> 2026-11-24 추가 — `dave2003_dry_coating_dem_mechanofusion_hybridizer_maic_three_devices` [Dave03] (R. Dave · W. Chen · A. Mujumdar · W. Wang · R. Pfeffer, *Adv. Powder Technol.* 14 (4) (2003) 449–470 · Walton 형 소프트 구 DEM 개관 · 장치 셋: 메카노퓨전 2D (host 1500 · 400 µm · 1200 kg/m³ · e 0.85 · K1 20,000 kg/s² · 틈 1.6 mm · 2000 rpm 10 s · 긁개 = 고정 구 셋) · Hybridizer 축소 3D (날 = 겹친 구 셋 × 6 · 순환관 대신 출구 → 재투입 · 공기 없음 · 400 µm · 2500 kg/m³ · 5000–25,000 rpm) · MAIC 자석 100 개 (점 쌍극자 힘 · 토크 식 1–6 · 진동장) · 게스트 · 점착 값 0) — **장치마다 응력 꼴이 숫자로 갈린다: MF = 긁개가 원심 벽 층을 깨 편차 운동 에너지 1.98 배 · 안쪽 조각 힘 ∝ ω^1.98 (본문 '선형' ↔ 범례 'ω²' · chen2004 와 같은 자료) / Hybridizer = 입자–경계 충돌 1.14 × 10⁶ ≫ 입자–입자 1.22 × 10³ /s (1000 개 · 10,000 rpm · 전 조건 370–1900 배) · 평균 충돌 속도 ∝ rpm^1.01 (2.50–12.74 m/s) · ∝ N^−0.25 (본문 '반비례') [판독] / MAIC = 진동장에서만 자석 운동 유지 · 게스트 = 시간 간격 ≤ 10⁻⁹ s 라 못 넣음 → 덩어리 하나의 충돌 셋 (host · 벽 · 두 벽 사이 압축 · 풀림 ∝ 충돌 속도 · ∝ 1/γ_게스트 · 계산 미보고)**.
> · 우리 믹서 축 대응 [카드 산술 · 추론]: 코팅 과정 DEM (Q3) 의 가장 싼 꼴 = **MF 꼴** (우리 드럼 덱 + 고정 원통 + 긁개 · 평균 충돌 0.29 m/s (chen2004) 면 B2-U 물성 SE–SE 겹침 0.32 % · 공기 없이 정성 일치 (원문 p.452) · 2000 rpm 1 s ≈ 14 h (chen2004 산술)) ↔ Hybridizer 꼴 (평균 2.5–12.7 m/s → 겹침 1.8–6.8 % · 1 % 계약에 E 4.6–119 배 · Δt 0.47–0.09 배 + 공기 항력 필수 (원문 p.452)) ↔ MAIC 꼴 (쌍극자 힘 새로 · 우리 공정 아님) / 충돌 꼴: MF (chen2004 계 평균) 입자끼리/경계 ≈ 7 ↔ Hybridizer 경계/입자끼리 ≈ 940 / 우리 덱의 SE parcel (CGF 151.4 · 실제 r 0.5 µm) = 이 논문의 게스트 장벽을 거친 입자로 돌아가는 셈 (parcel 이 게스트 물리를 지키는지 미검증) / 막 형성 = DEM (충돌 속도 분포 · 덩어리 경우 빈도) → MPM 단일 충돌.
> · ⛔ 넘지 말 것: 개관 (preliminary) · 계산 상세 대부분 [미확인] (Hybridizer 치수 · 강성 · 충돌 셈 정의 · MAIC B0 · f · 자석 크기) · MF 2D · Hybridizer 공기 없음 ('conservative') · 단분산 한 종 · 게스트 · 점착 · 막 0 · 장치끼리 공통 지표 없음 · 실험 대조 = 정성 서술 · 원문 안 어긋남 ('선형' ↔ ω² · 그림 9b 범례 뒤바뀜 · '반비례' ↔ N^−0.25 · 입자–경계 10⁶ /s ↔ 접촉 시간 · 강성 둔감을 실험 논문 [1] 로 인용 · 계산 rpm 25,000 > 장치 16,000) → 점착 대비 · rpm 최적 · 막 형성은 이 논문에서 가져오지 않는다 · 공백 검사 G1 · G2 · G4 없음 · G3 일부 (긁개 유무 = 벽 부착 ↔ 운동 세기 · 낮은 속도 = 되튐 · rpm 최적 없음).
> 2026-11-24 추가 — `damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0` [DAm22] (M. D'Amore · L.E. Daga · R. Rocca · M.F. Sgroi · N.L. Marana · S.M. Casassa · L. Maschio · A.M. Ferrari, *Phys. Chem. Chem. Phys.* 24 (2022) 22978–22986 · CRYSTAL · PBE0 · TZVP · 입방 F-43m (Li 24g) 의 Γ 허수 모드 → P1 의사 입방 −0.831 eV/f.u. · QHA · VRH · 진공 없는 2D 화학량론 슬랩 · Wulff · 정전 퍼텐셜 · 실험 · 입자 계산 · 점착 0) — **SE 쪽 청정 표면 에너지 (111) 0.297 · (001) 0.344 · (110) 0.291 J/m² = 위 · 아래 두 면 평균 (아래 Li₂S · LiCl · 위 PS₄ · 종결별 값 없음) · 면적 가중 ≈ 0.296 [카드 산술]** — kim2012 · garcia2017 (AM 쪽 청정 γ) 과 짝을 이루는 판가름 수 γ_A/γ_S 의 분모.
> · 우리 믹서 축 대응 [카드 산술 · 추론]: 청정 DFT 끼리 γ_A/γ_S = 0.58 (LiNiO₂ (003)) – 6.8 (NMC111 (012)) · SE→AM ÷ SE–SE Bo 비 1.5–4.6 → 어느 결합 규칙에서도 '비코팅 = SE 응집' 문턱 아래가 없다 · 덱 U 팔 (γ_AM/γ_SE 0.1) 을 γ_S 0.296 에 맞추면 γ_A 0.030 J/m² (NMC (104) 청정값의 1/26) · 2γ̄ 0.59 J/m² 를 JKR 에 넣으면 1 µm SE–SE 떼는 힘 0.70 µN · Bo 6.8–8.3 × 10⁷ (ρ 2.00 · 1.64) ↔ 덱 Bo_SE 0.21244 · 21.244 (parcel 설계값) · Capece 다돌기 어림 1.6–2.6 × 10⁶ → DFT γ 를 덱 CED 로 바로 쓰지 않는다 · lee2026 계산 W_ad(Li₆PS₅Cl | LiNiO₂) 0.78 ↔ 2γ̄ 0.58–0.69 → W_AS/W_SS 1.13–1.34 (다른 계산 종류).
> · ⛔ 넘지 말 것: 두 면 평균 (종결별 값 없음) · 청정 · 0 K · 진공 · 정적 · 분산 보정 언급 없음 · 총 표면 에너지 (IGC γ^d · 산염기 · AFM 힘 · W 와 다른 양) · Model 2 한 구조 · 슬랩 두께 · k 점 · BSSE 보정 여부 미기재 · Wulff 면적 원문 (10.8 · 8.1 · 81.1 %) 은 표 4 로 재현 안 됨 (재계산 22.1 · 8.3 · 69.6 %) · 점착 · 혼합 · rpm 0 회 → 공백 검사 G1–G4 모두 없음.
> 2026-11-26 추가 — `suharno2026_planetary_ballmill_dem_fea_nd2o3_nmc811_hybrid_supercapacitor` [Suh26] (B. Suharno · M.A. Wicaksono · W. Astuti, *Chemical Papers* (2026) online first · DOI 10.1007/s11696-026-06115-3 · Altair EDEM 2022.3 · 알루미나 공 30 개만 · Hertz–Mindlin no slip · 통 자전만 (공전 없음) · 단일 입자 충돌 선형 탄성 FEA · Nd₂O₃ 0.3–0.9 wt% 첨가 LiNMC 분말 100 · 300 · 500 rpm 30 min · PSA (DLS) · XRF · FTIR · XRD · FE-SEM/EDS · 전기화학 없음): 500 rpm 에서 입도가 가장 좁다 (D50 357 nm · span 0.38 · 315–455 nm 에 94.97 % [인쇄] · DLS 1 회).
> · 우리 코팅 공정 DEM 대응 [카드 §7 · §8]: A 등급 0 · B 등급 = 방법 · QC — (i) 매체만 푼 장치 DEM 의 결과는 '매체 운동' 이지 분체 상태가 아니다 (ii) 공전 · 긁개 · 안쪽 조각을 빼면 절대값을 옮길 수 없다 (긁개 없는 초임계 회전 통의 벽 고리 `Fig. 6d` = 메모의 '긁개 생략 불가' 반례) (iii) 회전 시작 전 88.8 m/s 같은 생성 인공물 · 흔들림 0 평탄 구간 · 표 ↔ 렌더 불일치 → S0 · S1 사전등록 QC 항목 · 비교는 무차원 (Fr · 벽 속도 비 · Δt 비율) 으로만.
> · ⛔ 넘지 말 것: DEM 의 rpm 효과 · 모든 DEM 수치 (속도 · 위치 · 운동에너지 · 각속도 · 힘) · FEA '42 GPa' (그림 ≈4.3 GPa · 정의 안 되는 양) · 100 · 300 rpm PSD (본문 ↔ 그림 · 표 라벨 반대) · '분쇄 → 재응집 → 해응집' 기전 · 'HSC 성능 향상' (시험 0) · 'NMC811' 실측 조성 (Ni ≈0.55) · 산화물 양극 분말 공정 — 우리 SE (LPSCl) · 압축 · 수송 · 코팅 값과 같은 표 금지.

> 2026-12-27 추가 — `khala2023_dry_powder_coating_regime_map_stokes_bond_dem` [Khala23] (M. Khala · C. Hare · V. Karde · J.Y.Y. Heng, *Front. Chem. Eng.* 5, 1301386 (2023) · DOI 10.3389/fceng.2023.1301386 · 3D DEM (EDEM · Hertz–Mindlin + JKR) · 날개 믹서 (FT4 · 지름 25 mm) · 큰 입자 (주인) 반지름 0.5–1 mm 에 작은 입자 (손님) 2 %w/w 를 입힘 · 32 가지 가운데 튀지 않은 24 가지 · 실험 대조 없음) — **건식 코팅 구역 지도이지만 우리 믹서 DEM 결과를 그 위에 놓지 않는다.**  세로축 St_def (날개가 넣은 일 ÷ 점착 에너지) 는 인쇄된 식으로 셈할 수 없다 (식 13 의 차원이 맞지 않고, 접촉 수를 곱하는지 · 토크 값이 원문에 없음 · 원 정의인 Khala 2021 은 받지 않음).
> · 가로축 Bo_HM (쌍마다의 JKR 떼는 힘 ÷ 무게를 겉넓이 분율로 가중한 조화평균 · [Cap15] 식 8 · 14 와 같은 꼴) 은 32 줄 모두에서 주인–주인 항이 99 % 이상이라, 이 설계 (표면 에너지 하나) 로는 손님–주인 점착과 주인–주인 점착의 몫을 가를 수 없다 [카드 산술] (저자의 풀이 "낮으면 손님–주인 힘이 약하다" 와 어긋나지는 않음 · 상마다 표면 에너지가 다른 우리 계로 옮길 때 문제).  저자의 어림 문턱은 Bo_HM 3.5 · St_def 500 이고 (p.12–13), SACnorm (닿은 손님의 투영 넓이 ÷ 고르게 나눈 값 · 닿기만 해도 셈) 0.8 선 (0.8 은 저자의 가정 · 실제 피복으로는 조합에 따라 3.0–13.5 % [카드 산술]) 은 Bo_HM 최소 3.5 (St_def 600), St_def 최소 약 300 (Bo_HM 7.5) 이다 [판독 Fig. 22A · ±0.1 · ±10].  Bo_HM 8.2 위는 크기비 10 만의 자료다 [카드 산술].
> · 오래 저으면 줄기도 한다 [판독 Fig. 21A · 색 되읽기 ±0.03 · 19 경우]: Bo_HM < 6 의 열두 경우 가운데 일곱은 SACnorm 이 봉우리에서 0.11–0.25 줄고 (St_def 약 2000 까지), Bo_HM > 7 의 일곱 경우는 0.03 이내다.  같은 Bo_HM 5.2–5.9 에서 끝 값이 0.65–0.95 로 갈린다 (50–380 rpm · 크기비 10 과 20).
> · 우리 값과 견준 줄 [카드 산술 · 판정 안 함 · 전제: AM_P : AM_S : SE 57 : 24.5 : 18.4 wt% · 혼합쌍 기하평균 · SE–SE 본드 수 0.21 (B1) · 21.2 (B2) 는 거친 입자 덱의 설계값]: 덱 값을 그대로 넣으면 Bo_HM 은 0.002–4.1 (B2 코팅 1.4–4.1 · 겉넓이 분율에 밀도를 넣는지에 따라 갈림) 이지만, 덱의 본드 수는 평형 겹침 힘 기준이라 이 논문의 떼는 힘 기준보다 6.75 배 크다 (`johnson1971_…` §7-1).  맞추면 0.0002–0.6 (B2 코팅 0.2–0.6) 으로 네 팔 모두 문턱 3.5 아래 · 지도 왼쪽 끝이고, 1/Bo_HM 의 80–99 % 가 AM–AM 항이라 "SE 가 AM 에 붙나" 를 말하지 않는다.  실제 1 µm 입자의 본드 수 (위 [Cap15] 줄의 1.6–2.6 × 10⁶) 면 지도 오른쪽 바깥이다.  손님 양: 그들 한 층의 4–17 % ↔ 우리 SE = AM 한 층 수용량의 0.70–0.88 (`hersey1975_…`).
> · 쓸 것 = 관측량: SACnorm 의 시간 곡선 (봉우리와 끝) · AM 마다의 표준편차 ↔ 무작위 폭 1/√N (N = AM 하나당 붙은 SE 수) · 두 AM 에 닿은 SE 를 두 번 세지 않기 (원문 평균은 1.09 까지 [판독 Fig. 2B]) · 섞은 평균 대신 쌍마다의 본드 수.
> · ⛔ "Bo_HM > 3.5 · St_def > 500 이면 코팅" 을 다른 계로 옮기지 않는다 (저자도 이 장치 · 침대 13 mm · 2 %w/w 에만 맞다고 적음 p.13) · ⛔ "작은 입자에도 맞음이 확인됨" 아님 (*"it is expected"*) · ⛔ 손님과 주인의 점착이 다를 때를 시험한 지도 아님 · 네 경우 (24 · 28 · 31 · 32번) 가 Table A1 과 Fig. 20 에서 다르다 (어느 쪽이 맞는지 모름 · 지도 오른쪽 Bo_HM > 8.2 는 무관 · 카드 §12-1).

> 2026-12-27 추가 — `tripathi2027_contact_models_fine_powder_adhesion_bond_number_review` [Trip27] (S. Tripathi … R. Davé, *Powder Technol.* 486 (2027) 123168 · 접촉 점착 식 리뷰 · 새 실험 없음 · DEM 없음 · 제약 분말) — **SE 점착을 유동성 (전단 시험의 흐름 함수 계수 FFC) 실측으로 맞추는 설계: 재는 묶음과 검사 순서는 가져오고, 여러 가루를 모은 본드 수 ↔ FFC 곡선을 뒤집어 점착 값을 얻는 데는 쓰지 않는다** (같은 가루의 상대 비교나 우리 가루로 새로 맞춘 곡선은 따로).
> · 곡선 (받은 그대로의 27 가루 · 본드 수 Bo = 매끈한 구의 떼는 힘 ÷ 자기 무게 · 원문에 식 없음): FFC ≈ 10·(Bo/636)^−0.324, Bo 636 아래는 10 으로 평평하고 끝은 Bo 7.7 × 10⁵ 에서 FFC 1 [판독 Fig. 15].  점착 두 배 → FFC 1.25 배 ↔ 가루 사이의 흩어짐 1.28 배 [카드 산술].  실리카로 코팅한 점 (Bo 는 손님 실리카의 값으로 셈) 은 자리를 읽은 44 가운데 21 이 90 % 띠 아래 (Bo 120–1230 · 점선보다 FFC 1.35–3.3 배 낮음) 고, Bo 110 아래는 모두 띠 안이다 [판독].  예압 · 습도 · 되풀이 오차는 원문에 없다.
> · 우리 값과 견준 줄 [카드 산술 · 판정 안 함]: 1 µm SE–SE 를 매끈한 구 둘의 힘 A·D/(24z0²) (A = 24πD0²γ · γ 표면 에너지 · D 지름 · D0 0.165 nm · 분리 거리 z0 0.4 nm · 밀도 2.00 g/cm³) 로 셈하면 Bo 1.6–2.6 × 10⁶ (표면 에너지 30–50 mJ/m² 가정) 로 점선의 끝보다 2.0–3.4 배 오른쪽, 곧 "매우 점착성" 등급까지만 말할 수 있다 (같은 셈으로 2 µm 면 끝의 안쪽).  위 [Cap15] 줄의 같은 숫자는 돌기 200 nm (세 접촉) 에 앞 계수 1/12 을 쓴 값이다.  돌기끼리 닿는다고 보고 1/24 로 맞추면 그 절반 (끝의 1.0–1.7 배) 이고, 돌기가 상대의 매끈한 겉에 닿으면 1/12 이 맞아 그대로다.  거친 입자 덱의 SE–SE 본드 수 0.21 (B1) · 21.2 (B2) 는 떼는 힘 기준 (÷ 6.75 · `johnson1971_…` §7-1) 으로 0.03 · 3.1 인데, 크게 키운 입자의 설계값이라 이 축과 같은 양이 아니고 이 곡선으로 덱을 맞출 수 없다.
> · 옮길 때 주의: 같은 구 둘의 점착이 식 3.14 (A·D/z0² 의 앞 계수 1/12) 와 Fig. 3b · 12a · 14 (1/24) 에서 두 배, Fig. 7 · 8 (1/48 · Fig. 8 은 [48] 에서 옮긴 그림) 에서 네 배 다르다.  1/12 은 구–평면이면 맞아 정의 차인지 인쇄 잘못인지 원문으로 가를 수 없고, Fig. 15 가 어느 쪽인지도 없다.
> · 쓸 것: 크기 분포 (d3,2) · BET · SEM · 표면 에너지를 먼저 재고, BET 가 크기 분포로 셈한 겉넓이보다 훨씬 크면 매끈한 구 규약을 쓰지 않는다 (속 기공 · 잔알 · 뭉침도 같은 신호 · p.15–16).  FFC 는 예압과, 점착은 떼는 힘 (nN) · 본드 수 규약과 함께 적는다.
> · ⛔ 눌려 항복한 접촉에는 쓰지 않는다 (JKR · DMT · Maugis–Dugdale 은 *"do not apply in this case"* p.4) · ⛔ "가장 좋은 돌기 크기 ∝ 지름^0.67" 은 옮기지 않는다 (식과 Fig. 3c 의 점은 약 1/3) · ⛔ Fig. 9 (코팅 전 ÷ 코팅 뒤의 힘 비 ↔ 지름) 의 매끈한 구 선은 "비가 지름에 비례한다" 까지만 쓰고 크기는 옮기지 않는다 (1 µm 의 0.94 는 돌기 지름을 0 으로 넣어 두 구가 떨어진 채 남은 셈이고, 닿은 매끈한 구면 17 · 손님 20 nm [카드 산술]).

### H-14. `nadernia2026_dry_mechanochemical_linbo3_coating_hebm_ncm811_lpscl_cathode` — (실험 · DEM 0 · DFT 0) **고에너지 볼밀 (Emax 1200 rpm) 이 AM 을 원료 크기의 구로 두지 못하게 한다** — 공정 에너지는 셀 수 없다 (2026-12-21 · 듀엣 · N-204)
> Nadernia … Kwade · Michalowski · Finsterbusch 2026 *J. Power Sources* 696, 241545 (TU-BS IPAT · FZJ) · [Nad26HEBM] · NCM811 70 : LPSCl 30 wt (NEI d50 2 µm 인용) · 손 혼합 ↔ Emax HEBM 1200 rpm 10 min × 2 · LiNbO₃ 섞기 (5 · 1.5 wt%) ↔ 건식 기계화학 코팅 (전구체 공분쇄 + 450 °C 3 h · 2.5 wt%) ↔ ACN 몇 g 회수 · 500 MPa 성형 · 운전 25 MPa.
> **주는 것 (정성 · 입력 아님)**: ① 상용 다결정 NCM811 (2 차 ≈3–4 µm) 이 HEBM 10 min 으로 *"less than ~100 nm"* 까지 쪼개짐 (p.4 · 그림 4c STEM 1 장) — 밀링 전처리한 복합체를 D0 로 그릴 때 AM 을 원료 크기의 단단한 구로 두면 크기 관계가 뒤집힌다 (AM ≪ SE) · 조건 R7 의 공정 쪽 실례 ② 같은 조성에서 손 혼합 ↔ HEBM 첫 방전 54.5 ↔ 104.7 mAh/g (14 mAh/cm²) [판독 그림 5] = +92 % [카드 산술] (원문 '≈48 %' 는 분모를 HEBM 값으로 잡은 수) — 혼합 강도가 접촉 (이용률) 을 바꾼다는 방향은 frankenberg2025 (E_m 축) 와 같다.
> **못 주는 것**: 볼 질량 · 장입 · 충전율 [미확인] → E_m · E_col 로 환산 불가 (frankenberg2025 와 달리 볼 DEM 없음) · 기공률 · 밀도 · 두께 · 탈압 0 · 입도 분포 0 · 셀 하나 · 탄소 (C65) 가 Reference · HEBM 셀에만 있어 LNO 셀 비교는 통제 안 됨.
> ⛔ 값 전이 0 · 결과 전 대조 0 · DEM 03 수치와 나란히 두지 않는다.

### H-15. `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` — (CFD-DEM · 실험 0 · 혼합 장치 축) 2026-12-21 전수조사로 머리를 붙임 (전에는 H-13 밑 덧붙임 줄)

> 2026-12-18 추가 — `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` [Cao27HSD] (X. Cao · Y. Wu · F. Zhong · D. Liang · L. Li, *J. Appl. Fluid Mech.* 20(2) 408–423 (2027) · CFD-DEM 2 방향 (Fluent k-ε + EDEM Hertz–Mindlin · 항력만) · LFP + NMP 습식 고전단 분산기 프리믹싱 챔버 · DFT 0) — **습식 슬러리 믹서 DEM 의 첫 카드 · 입자 = '등가 매개변수' 탄성 구 (0.3–2 mm · E 10⁷ Pa)**: 흡입 압력: 1000 r/min 결손 없음 (+7.54 kPa) · 2000 → 4000 r/min −1.83 → −23.94 % · 0.5 s 남은 입자 227 → 538 · 동력 0.169 → 14.681 kW [인쇄] → 3000 r/min · 곡선 날개 흡입 최대 · 검증 = 입자 없는 물 유량 세 점 (오차 12.5–17.3 %)
> · 우리 믹서 축 대응 [카드 추론]: 우리 건식 드럼 DEM (Lacey M) 과 다른 공정 · 다른 영역 (고체 분율 ~1.4×10⁻⁵ [카드 산술] — 접촉 계수가 결과에 거의 안 들어감) · 줄 수 있는 것 = DEM 한계 문장 꼴 (*"not the true particle size but an equivalent parameter"* · *"not a coarse‑graining or scale‑up method"*) 과 검증 범위 밖 양을 '검증 안 됨' 으로 적는 꼴 · 혼합 지수 0 건.
> · ⛔ 넘지 말 것: 압력 · 동력 · 입자 수 절대값을 우리 축에 놓지 않는다 · 입경 비교는 개수 고정 (질량 d³ 교락) · Re 3.19×10⁵ 재현 안 됨 · 그림 18b 583 ↔ 본문 573 · 분산 챔버 생략 · 0.5 s · 응집 · 변형 · 파쇄 없음.

### H-16. `bazzoun2026_resonant_acoustic_mixing_se_coating_ionic_percolation_high_loading_cathode` — (실험 · DEM 0 · 볼 없는 공진 음향 혼합) 2026-12-21 전수조사로 머리를 붙임 (전에는 H-14 밑 덧붙임 줄)

> 2026-12-21 추가 — `bazzoun2026_resonant_acoustic_mixing_se_coating_ionic_percolation_high_loading_cathode` [Bazz26RAM] (A.M. Bazzoun · S. Hink · K.P. Birke, *Chem. Eng. J.* 543 (2026) 178637 · Mercedes-Benz · Stuttgart · 실험만 · DEM 0) — **공진 음향 혼합 (LabRAM II · 58–62 Hz · 100 G 30 min · 볼 없음) ↔ 행성 볼밀 (ZrO₂ 5 mm · 500 rpm 30 min)** 한 점씩 · NMC811 : LPSCl : CNF : PTFE = 85 : 12.7 : 2 : 0.3 wt% (SE 28.9 vol% [카드 산술]) 건식 막 → 400 MPa 뺀 뒤 기공 **0.29 → 0.18** · σ_ion,eff 0.047 → 0.084–0.086 mS cm⁻¹ · σ_elec,eff −30 ~ −37 % · 입도 평균 BM 10.4 (둘째 봉우리 ≈40–50 µm [판독]) · RAM 7.3 µm.
> · 우리 믹서 축 대응 [카드 추론]: '혼합 상태 → 압밀 기공 · 수송' 의 실측 크기 (같은 조성 · 같은 압력에서 기공 0.11 · σ_ion ×1.8) = 혼합 DEM → 압밀 DEM 으로 **출발 배치를 넘겨야** 하는 근거 · 압밀 결과 보고에 출발 배치 꼬리표 (무작위 · 부착 · 덩어리).
> · ⛔ 넘지 말 것: 피복률 · 퍼콜레이션 수치 0 (EDX 정성 · '부착' 은 저자 해석) · 혼합 조건 한 점씩 · RAM 채움률 · 가루 질량 · 에너지 미기재 · RAM 전극이 ≈17 % 얇고 면 질량 ≈5 % 작음 (율 비교 교락) · RAM σ_ion · BM σ_elec 본문 평균이 SI 표와 다름 · 형태 조절 주장 근거 = ref [46] (합금 논문) 하나.

### H-17. `hua2027_vibration_jet_fluidized_bed_high_intensity_dry_mixing_lfp_li3incl6_cathode` — (실험 · DEM 0 · 진동 제트 유동층 ↔ 고강도 믹서) 2026-12-22

> 2026-12-22 추가 — `hua2027_vibration_jet_fluidized_bed_high_intensity_dry_mixing_lfp_li3incl6_cathode` [Hua27FB] (Z.C. Hua · F. Frankenberg · M. Kissel · J. Janek · S. Heinrich · A. Kwade, *Powder Technol.* 485 (2027) 123155 · TU Hamburg · TU Braunschweig · JLU Gießen · 실험만 · DEM 0) — **진동 (17.6 Hz · 1 mm) + N₂ 제트 (7 bar · 0.4 · 0.8 mm · 1 · 10 cm) 유동층 Ø10 cm · 100 g · 1–90 min ↔ Picoline/Nobilta 믹서 4–40 m/s · 15 g · 5–60 min** · LFP : Li₃InCl₆ : C65 = 58 : 38 : 4 wt% (바인더 없음) → 유동층 0.4 mm · 1 cm 와 믹서 40 m/s 가 둘 다 0.1C 10 회 평균 ≈110 mAh g⁻¹ [인쇄] (유동층 0.8 mm 노즐은 1 cm ≈39 · 10 cm ≈2 [판독 `Fig. 9`]) · LIC 화상 x₅₀ 10 → 2.5 (시간) · ≈12 → ≈2.5 µm (끝 속도) [인쇄] · 3.45 MPa 전자 가루 전도도 0.034 → 0.0012 · 0.040 → 0.0002 S cm⁻¹ [판독].
> · 우리 믹서 축 대응 [카드 추론]: ① **비에너지는 경계를 적고 비교한다** — 믹서 = ∫(P − P₀)dt/m (빈 장치 동력 뺌) · 유동층 = 제트 등엔트로피 일 (압축기 뺌) · 입자 DEM 의 충돌 소산은 또 다른 양 → 셋을 한 축에 놓지 않는다.  '4–6 배 적음' 은 유동층 0.4 mm · 1 cm 한 조건의 끝 용량 근처 값이고 (0.8 mm 노즐은 에너지를 약 네 배 넣고도 ≈39 · ≈2 mAh g⁻¹ [판독 `Fig. 9`]) 용량 ≈60 에서는 ≈3 배 [카드 산술] ② 40 m/s 60 min 에너지의 ≈66 % 가 첫 5 min 에 들어간다 [카드 산술] → **혼합 시간 ≠ 응력 수** (같은 믹서의 kissel2026 은 60 min 38 MJ kg⁻¹ ↔ 여기 6.3 — 재료 · 배치 · 벽 부착에 크게 흔들림) ③ 압밀 계산의 SE 출발 입도 = 혼합 **뒤** 입도라는 꼬리표 ④ 끝 용량이 같아도 전자 전도도는 ≈5 배 다르다 → 혼합 상태는 두 양 이상으로 판정.
> · ⛔ 넘지 말 것: 할라이드 + LFP (≈0.5 µm) — 황화물 접촉 · 압밀 · 수송 보정값으로 쓰지 않는다 (원문도 응력 세기 재보정 필요 p.2 · p.11) · 이온 전도도 · 접촉 면적 · 기공률 · 두께 **0** ('이온 퍼콜레이션 향상' 은 용량에서 추론) · 압력 셋 (380 만들기 · ≈80 돌리기 · 3.45 MPa 가루 측정) 섞지 않기 · 예시 화상 한 장 (그림 5a · 시료 미기재) 의 LIC 넓이 몫 ≈9–14 % ↔ 고체 부피 몫 ≈45 % — 넓이 = 부피로 보면 약 1/3 이하만 잡혔을 수 있다 [판독 + 카드 산술 · 밀도는 다른 카드] · 혼합 뒤 조성 (CB 비산 · 벽 부착) 미확인 · 셀 수 · 오차 띠 정의 미기재 · 입자 속도 · 충돌 에너지 숫자 0.

## I. 계면 점착 · 인터레이어 트랙 — **W_ad ↔ G_c 를 섞지 않는 축** (2026-09-23 신설)

> **왜 절을 새로 여나.** §A–§H 는 압밀·수송·형상·혼합 축이고, **계면 점착(박리) 축은 없었다.**
> 작업 브랜치 새 트랙 `docs/adhesion_agc_interlayer_20260923.md` 가 LPSCl ↔ Ag–C 인터레이어와 Ag–C ↔ VGCF 의
> **임계 점착에너지**를 묻고, 그 3 단계가 우리 **LIGGGHTS DEM 박리 시험** (구동/적층압 P 로 누른 뒤 θ 로 당김 →
> `G = (F/b)(1 − cos θ)` → **G_c,eff(P) 곡선, 소성 소산 미포함 = 하한**) 이다. 이 절은 그 시험의 **독립 대조 표적**을 모은다.
>
> ⛔⛔ **이 절 전체에 걸리는 전제 셋**
> · **W_ad(열역학 점착일, 원자·DFT) ≠ G_c(실용 박리·파괴 에너지)** — 문헌 실험값은 전부 **G_c 부류**다. DFT W_ad 와 같은 줄 금지.
> · **적층압(stack)은 실접촉 면적을 통해 들어온다** → 원자 W_ad 가 아니라 **DEM 층**의 변수다 (트랙 문서 §2).
> · **frame[4]**: 문헌 값은 **대조 표적이지 보정 표적이 아니다** — sjkr cohesion 을 문헌 곡선에 맞추지 않는다.
> ⚠ 우리 DEM 박리 결과는 **아직 0 건**이다 (트랙 상태 ⬜ 설계). 아래는 "무엇과 비교할지" 의 사양이지 비교 결과가 아니다.

### I-1. `liao2025_interfacial_adhesion_li_plating_carbon_interlayer` — ★★★ 이 트랙의 **유일한 정량 G_c(P) 곡선**, 단 압력은 *lamination* 이다

> **무엇을 주나.** 카본블랙(≈30 nm)·하드카본(≈3 µm) + PVDF 14 wt% 인터레이어를 **Li₆PS₅Cl 펠릿**에 100–800 MPa 로 lamination 하고
> 180° Kapton 박리 + **박리 팔 소성굽힘 보정**(Kim–Aravas 식 에너지 수지)으로 Γ 를 낸다:
> amorphous **9 ± 2 / 15 ± 2 / 26 ± 4 / 41 ± 5 J m⁻²** @ 100/200/300/400 MPa, hard **1 / 3 / 7 / 11 / ≈12** @ 100–500 MPa.
> 그리고 **Γ_carbon–SE ≳ ≈10 J m⁻² 에서 Li 석출이 SE 쪽 → CC 쪽으로 넘어간다**(Fig. 3·5, 두 탄소계 공통).
>
> **★ 우리 축에 닿는 곳 넷.**
> ① **DEM 박리의 대조 사양이 정해진다** — P_lam ∈ {100, 200, 300, 400} MPa 스윕, 비교는 **보정 Γ 열**(2F/b 열이 아니다: 보정 계수 0.41–0.64),
>   파괴 위치(계면 / 인터레이어 응집 / 박리 팔)를 함께 기록.
> ② **Γ ∝ P_lam (amorphous) — Tabor 면적 가설의 검정 가능한 예측** (digest §13-4 산술): Γ/P = 0.090·0.075·0.087·0.103 J m⁻² MPa⁻¹,
>   원점 통과 기울기 0.094. A_real/A_nom ≈ P/H 에 W_eff 일정이면 선형 ⇒ **우리 DEM 이 cohesion 일정에서 G_c ∝ P 를 못 내면 접촉면적–압력 관계가 다른 것**.
>   hard carbon 의 초선형 개시(Γ/P 0.010 → 0.028)는 **입자(3 µm) / 기판 거칠기(0.5–1.0 µm) 비** 축 — DEM 두 번째 스윕 후보.
> ③ **W_ad 와 G_c 의 간극을 실측으로 보여준다** — 41 J m⁻² 는 화학결합 W_ad 상한(~5)의 ≥ 8배, 그리고 같은 LPSCl 의 K_IC 환산 벌크 G_c(≈3–5)보다 큰데
>   파괴는 **계면**에서 났다 ⇒ Γ 의 대부분은 박리되는 **탄소/PVDF 층의 소산**. 트랙 문서 §6 결론 ①(*"약한 쪽이 상한"*)은 **가역 분리일 층위에서만** 성립한다.
> ④ **MPM 이 채울 반쪽** — "lamination 압↑ → 소성↑ → conformal"(Fig. 1b,c)은 우리 MPM **소성 vs 강체 coverage** 차와 같은 현상.
>   A_real(P) 를 우리가 내면 Γ(P) 를 **면적 몫 × 소산 몫**으로 분해할 수 있다 (논문이 하지 않은 것).
>
> **⛔ 인용 금지 / 한정어**
> · **"적층압(stack) 100 → 400 MPa 에서 4배" 로 쓰지 말 것** — lamination(제조 압착)압이다. 운전은 **5 MPa · 60 °C 고정**.
>   (작업 브랜치 트랙 문서 §6 표의 "적층압" 표기가 이 오해를 부른다 — digest §7-4 에 정정 권고.)
> · **Ag 가 없다** — Ag–C 인터레이어로 값 이식 금지. 문턱 ≈10 J m⁻² 도 **탄소+PVDF / SS 집전체 / 5 MPa / 60 °C** 조건의 값.
> · **상단 값은 하한** — amorphous 600 (65 ± 5), hard 600/800 (16 ± 1 / 18 ± 1) 은 **tape/탄소 파괴**. Fig. 5c 의 "16 J m⁻²" 라벨도 하한.
> · **SI Table S1 hard 500 MPa "128±3" 은 오타** — Fig. 5a figure-read ≈12.
> · **문턱 괄호가 성기다** — hard: 11 ± 2 → SE · ≥16 → CC; amorphous: 9 ± 2 → 혼재, 200/300 MPa 석출 시험 없음. "≈10" 은 요약값.
> · **실제 셀의 CC/탄소 인성은 미측정** (lamination 후 주조 박 제거 → 10 µm SS 박 적층). 7 ± 1 J m⁻² 는 **주조 상태** CC 계면 값.
> · **frame[5] 위치**: 실험이 가진 반쪽 = G_c(P) + 석출 위치 · 없는 반쪽 = A_real · 소산 분해 · W_ad · traction–separation — **DEM(박리력·접촉) + MPM(소성 conform)** 의 자리.

### I-2. `tabakovic2026_mechanical_stress_eis_ica_drt_dfn` — (인접 축 · 점착 아님) 적층압이 들어오는 **접촉 아닌 두 번째 통로**의 크기

> **무엇을 주나.** 액체 전해질 graphite/NMC 파우치에서 DFN(PyBaMM) + 2-스케일 선형탄성 역학을 완전 결합해
> 정수압 σ_h = 0 / 1 / 10 MPa 의 ICA · EIS · DRT 를 **시뮬레이션**한다. 통로는 **화학퍼텐셜 `μ = μ_c − Ωσ_h`** (+ Chu–Lee D_eq, 응력 증강 BV) 뿐이고
> **접촉 저항·접촉 면적은 모델에 없다**. ⚠ **SSRN 프리프린트 — 동료심사 전 · 실험 0 건.**
>
> **★ 우리 축에 닿는 곳 둘.**
> ① **점착 트랙 §2 의 "구동압은 실접촉 면적을 통해 들어온다" 에 대한 보완 통로의 자릿수** — 논문 자신의 식(Eq. 44)+Table 3 로 전셀 OCV 이동
>   `(Ω_p − Ω_n)σ_h/F = 0.097 mV MPa⁻¹`, 그림(벡터 판독)은 **0.97 mV MPa⁻¹** (정확히 10배 불일치). 어느 쪽이든 **mV 급 OCV 강체 이동**이지 저항 스케일이 아니다
>   ⇒ ASSB 적층압(5–70 MPa)의 임피던스 효과는 **접촉 통로(우리 Holm · Tabor · STEP3)** 가 주역이라는 구도를 흔들지 않는다 (이 digest 의 추론).
> ② **압력 간 EIS 비교 규약** — 모델 안에서 압력 효과의 **부호가 SoC 에 따라 뒤집힌다**(호 폭 3.64 V −5.5 % · 3.72 V +0.5 % · 3.98 V +6.5 % @10 MPa, 벡터 판독)
>   ⇒ 우리 `scripts/eis_drt_ica.py` 결과나 실험 EIS(`eis_fit.py`)를 적층압별로 나란히 놓을 때 **SoC 고정인지 전압 고정인지** 적는다.
>
> **⛔ 인용 금지 / 한정어**
> · **mV/MPa · % R_ct 수치 인용 금지** — (a) 그림이 논문 식보다 **정확히 10배** 크고(두 전극 모두), (b) 본문의 EIS 기전("고정 전압에서 화학량 조정")과 달리
>   부록 Fig. A.6·B.7 은 **같은 SoC · 다른 전압** 상태이며 화학량 변화가 **~10⁻⁶** 이라 ±5 % R_ct 를 설명 못 한다. α_m 미기재.
> · **액체 LIB** — 고체전해질·SE 접촉·기공 닫힘 효과가 전부 없다. ASSB 값으로 옮기지 않는다.
> · **frame[4] 위치**: 실험 검증이 없으므로 **교차검증 상대가 아니다**. 방법(물리 기반 합성 EIS/DRT)과 기전 가설의 원전으로만.

### I-3. `song2025_porous_argyrodite_modulus_fracture_toughness` — ★★★ **SE 쪽 파괴에너지의 실측값** + 순수 SE 압밀체 탄성의 **안 쓴 검증 표적**

> **무엇을 주나.** 다공(13 ± 2 %) Li₆PS₅Cl 펠릿(1 µm, 360 MPa, 60 °C 2 h)의 mm 스케일 **외팔보 영률 4.7 ± 1.1 GPa** · **CT 파괴인성 0.17 ± 0.03 MPa·m^½**
> (시편별 FE, 혼합모드 보정, 속도 무관). 저자 G_c = K²/E = **6.15 J m⁻²**, 평면변형(ν 0.37) = **5.31 J m⁻²** (digest 산술).
>
> **★ 우리 축에 닿는 곳 셋.**
> ① **박리 파괴 경로의 기준 자릿수** — Liao(I-1) 탄소/LPSCl Γ 9–41 J m⁻² 가 LPSCl 벌크 G_c(5–6) 보다 **큰데도 파괴가 계면에서** 났다
>   ⇒ 박리 인성의 대부분은 박리층 소산. 우리 DEM 박리에 SE 기판 결합을 넣으면 그 파괴에너지를 **≈5 J m⁻² 급**으로 두고 **경로(계면 vs SE 내부)를 모델이 고르게** 한다.
> ② **순수 SE 압밀체 탄성 = 두 번째 frame[4] 표적** — Song 펠릿(13 % @360 MPa)은 우리 순수 SE 앵커(Minnmann ≈10 % @300 MPa)와 **거의 같은 압밀 상태**다.
>   DEM(E_eff 1.35)·MPM(E 1.53, ν 0.49) 의 **압밀 후 순수 SE 침대**에 소변형 굽힘/제하를 걸어 겉보기 E 를 재면 **다공도 밖의 독립 교차검증**이 된다.
>   (다공도만으로 22.1 → 4.7 GPa 를 설명하려면 (1−p)ⁿ 의 n ≈ 11 — **접촉 유연성**이 지배한다는 digest 산술 = frame[2] 와 같은 방향.)
> ③ **A10 CZM G_c 앵커 3중화** — Bucci 2.8 ± 1.8 · Fan §3.5 환산 3.24 · **Song 실측 5.31 / 6.15**. 셋의 **E 가정이 다르다**(18.5 · 24 · 4.7) — 같은 K 라도 E 가 작으면 G_c 가 크다.
>
> **⛔ 인용 금지 / 한정어**
> · **E 4.7 을 우리 E_eff 1.35/1.53 옆에 "같은 양" 으로 놓지 말 것** — 저쪽은 **압밀 후 소변형 탄성**, 우리 쪽은 **압밀 과정 접선 강성의 연화 대리**.
> · **벌크값을 입자 입력으로 넣지 말 것** — 접촉 유연성 이중 계상. 입자 입력 = 결정/국소(DFT 22.06, 나노압입), Song = 창발 침대 검증용.
> · **경도 미측정** · **다공도 한 조건** · ν 0.37 은 조밀 결정 DFT 값 · G_c 규약(평면응력 6.15 / 평면변형 5.31) 명시.
>
> **2026-11-12 보탬 — Bucci 2.8 ± 1.8 의 원천 확인** (`mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation` · 원문 = 저자 원고판): 이 앵커는 **70Li₂S–30P₂S₅ 유리 · 150 °C 풀린 시편 · Vickers 9.8 N 균열 길이 (Anstis k 0.016 · 평면변형 Mode I 의 근사)** 의 K_Ic 0.23 ± 0.04 와 **ν 0.3 가정** E 18.5 ± 0.9 GPa 에서 왔다.  K²/E = **2.86** (평면응력) · K²(1 − ν²)/E = **2.60 J/m²** (평면변형) · 안 풀린 시편 (0.34 ± 0.08) 이면 **6.25 / 5.69** [카드 산술] · 원문 표준편차만 전파하면 ±1.0 — **±1.8 은 원문 값으로 재현되지 않는다** (Bucci 원문 확인 필요).  ⇒ 세 앵커는 재료 (유리 ↔ Li₆PS₅Cl) 와 E 가정 (18.5 · 24 · 4.7) 이 모두 다르다 — Song 이 Li₆PS₅Cl 벌크 실측 유일.

### I-4. `spencerjolly2023_ag_graphite_interlayer_operando_xrd` — ★★★ Ag–C 인터레이어가 **운전 중 무엇으로 바뀌는가** — 계산할 계면 목록을 정한다

> **무엇을 주나.** Ag–**흑연**(Ag 5.7 vol%, PVdF 10 wt%, 5 ± 1 µm, **400 MPa 공압착**) ‖ Li₆PS₅Cl ‖ Li, 적층압 **2 MPa** 의 operando PXRD + SEM/EDX.
> 충전: 흑연 **전기화학 삽입** → LiC_x 가 Ag 와 **화학 합금화**(Li_xAg → LiAg → Li₉Ag₄ → Li₁₀Ag₃; LiC₆ 만 LiAg 형성) → CC 쪽 **Li₁₀Ag₃ + Li 금속** 층.
> 방전: 역경로 아님. **CCD 2.0 안정 · 2.5 mA cm⁻² 단락 (60 °C) — 흑연 단독과 같다.** Ag 의 효과 = CC 쪽 층 **균일화·가역화**.
>
> **★ 우리 축에 닿는 곳 셋.**
> ① **DFT W_ad 계산 목록** — 운전 조건을 대표하려면 pristine Ag|LPSCl 만이 아니라 **LiC₆ 또는 Li_xAg|LPSCl(충전 상태 SE 쪽)** 과 **Li₁₀Ag₃/Li|CC** 가 필요하다 (트랙 DFT 요청 P3 의 문헌 근거).
> ② **계면이 셋이다** — CC 쪽 석출 = **인터레이어/CC 계면이 운전 중 벌어진다**. I-1(Liao) 의 "탄소/SE Γ ≳ ≈10 J m⁻² 면 CC 쪽" 과 이 논문의 400 MPa 공압착 층이 **같은 구도로 맞물린다**
>   (점착은 이 논문에서 미측정 — digest 의 종합). ⇒ DEM 박리는 **인터레이어/SE** 와 **인터레이어/CC** 를 둘 다 잰다.
> ③ **속도 한정** — ≥ 2.5 mA cm⁻² 에서는 흑연 삽입이 못 따라가 Li 가 **인터레이어/SE 계면**에 석출(Fig. S3) → 덴드라이트, Ag 무관. "점착이 석출 위치를 정한다" 는 **저·중율 한정**.
>
> **⛔ 인용 금지 / 한정어**
> · **점착·응력·부피변화 수치 없음** — "합금 부피변화 → 박리" 는 인용 서술. 이 논문을 G_c 대조 표적으로 쓰지 않는다 (대조 표적은 I-1 · I-3).
> · 탄소는 **흑연**(Samsung 원조는 카본블랙) · Ag/흑연 **입자 크기 미기재** → DEM 입력으로 직접 못 옮긴다.
> · 저율(상온) vs 고율(60 °C) — 속도 효과에 온도가 섞여 있다. CCD 는 대표 곡선 1 개씩(셀 수 미기재).

### I-5. `giovannetti2008_doping_graphene_metal_contacts` — ★★ Ag|탄소가 **약결합군**이라는 분류의 원전 + 계면 쌍극자·도핑 부호의 거리 의존

> **무엇을 주나.** VASP-PAW **LSDA**(vdW 없음) · 금속 (111) 6층 + 그래핀 1장(한쪽 면) · 쌍극자 보정. 약결합 Al·Cu·Ag·Au·Pt (d_eq ≈ 3.3 Å · ΔE ≤ 0.043 eV/C · 원뿔 유지) vs 화학흡착 Co·Ni·Pd (≤ 2.3 Å · 0.084–0.160 eV/C). **Ag: 3.33 Å · 0.043 eV/C · 평형 n 도핑 (figure-read ≈ −0.32 eV) · d ≳ 3.7 Å 에서 p.** (수치는 메인이 PDF `Table I`·각주 [18] 텍스트로 재대조.)
>
> **★ 우리 축에 닿는 곳 셋.**
> ① **가설 전반부 원문 확인** — "Ag 는 약결합군" ✅. 후반부 "분산 없는 계산기로는 기하가 안 잡힌다" 는 이 논문에 **없다** (LSDA 단독) → 우리 E(d) 의 D3 켬/끔 곡선으로 확인 (계획 §0′ ΔD3 분해로 추가 비용 없음).
> ② **크기 구간 ≠ 기전의 반례** — 같은 LSDA 에서 화학흡착 Pd 0.52 · Ni 0.77 · Co 0.99 J/m² (우리 환산, 0.3863 C/Å²) — Codex BV "저·고 접착 구간" 결정의 문헌 근거.
> ③ **DFT 설정** — 비대칭 슬랩 **쌍극자 보정**(요청서 규약 · 우리 QE 경로에는 0 건) · 도핑 부호가 d 에 민감 → W 와 함께 d_eq · 일함수 · ΔV · Δn(z) 보고.
>
> **⛔ 인용 금지 / 한정어**
> · LSDA 값을 DFT W(PBE+D3) 와 같은 줄에 놓지 않는다 — 범함수 · 계(그래핀 1장) · 격자(a = 2.445 Å 고정, 금속 변형) · 보고량이 다르다. G_c(I-1 · I-3)와는 더더욱.
> · "physisorption" 은 논문 용어가 아니다 (weak bonding) · Ag 셀·변형률·밴드 그림 없음 (`Fig. 1` 캡션 누락).


---

### I-6. `pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament` — ★★ SE 쪽 **이상 벽개(DFT)** 의 자릿수 · W_ad 슬랩 종결의 원자 모형 원전

> **무엇을 주나.** VASP-PBE(vdW 없음) · PS₄ 보존 (100) 슬랩의 파괴에너지(= 2γ): Li₂S-deficient **0.20** · Li₂S-rich 0.74 · (110) 화학량론 **0.37 J/m²** (`Table 4`, 메인이 PDF 로 재대조). 같은 (100) 면 **화학량론 벽개 ≈ 0.47 J/m²** (= (0.74 + 0.20)/2, 우리 산술).
>
> **★ DEM 쪽에 닿는 곳.** ① **SE 의 가장 약한 이상 벽개 ≈ 0.37–0.47 J/m² (PBE)** — W(LPSCl|Ag) 가 이보다 크면 박리가 계면이 아니라 SE 안에서 난다. 0.20 을 문턱으로 쓰면 SE 를 2배 넘게 약하게 잡는다. ② DEM 의 γ 칸에는 F 의 **절반**. ③ 실용 G_c(I-3 [Song25Mech])는 이상 벽개의 10배 이상 — **다른 부류**라 같은 줄 금지.
>
> **⛔ 인용 금지 / 한정어** · 0.20 을 "LPSCl 벽개 에너지"·"γ" 로 단독 인용 금지 (대칭 비화학량론 · μ 조건값 · 2γ) · `Table 5` 의 G 3.4 GPa 인용 금지 (출처 불명).

### I-7. `zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector` — (인접 축 · 점착 아님) **저적층압 0/1/4 MPa 운전의 실측 사양** — 정간극 지그에서 적층압은 *출력*이다

> **무엇을 주나.** 무음극 Li₂S–PI₃ | LPSCBr | **Na 집전체** 전고체 Li–S 셀(Ø10 mm)을 **볼트로 조이는 정간극 지그 + 하부 하중센서**(`Fig. 6a`)로 0 / 1 / 4 MPa 에서 돌리고 in-situ 압력을 기록한다(*Adv. Energy Mater.* 2026, e71471). 제조압은 SE 250 · 양극 400 · Na 25 MPa (SI §1.3) — 운전압과 **두 자릿수** 떨어져 있다.
> · **"4 MPa" 셀** (Li₂S 1.45 mg cm⁻², `Fig. 6d`): 시작 `figure-read ≈`4.3 → 휴지 ≈20 h 동안 **≈3.55 MPa (−17 %)** → 운전 띠 **≈3.4–3.8 MPa(≈100 h) / ≈3.2–3.7 MPa(≈400 h)** · 충전 때 상승 / 방전 때 하강, 전압과 동기 · 호흡 진폭 **ΔP ≈0.35–0.5 MPa**.
> · **"1 MPa" 셀** (`Fig. S13`, 로딩 미기재): 시작 ≈1.31 → ≈1.19 · 활성화 봉우리 ≈1.55 · 정상 **≈1.22–1.40 MPa**(진폭 ≈0.15–0.18) — **명목보다 평균 ≈30 % 높다**. 센서 분해능 계단 ≈0.0125 MPa 가 보인다.
> · **접촉 포화** (`Fig. S14`, 초기 HF 절편): 0 MPa ≈50 → 1 MPa ≈20 → 4 MPa ≈18 Ω cm² (10 사이클 뒤 `Fig. 6e`: ≈39 / ≈14 / ≈8.5). 성능: 300 사이클 4 MPa 92.2 % · 1 MPa 70.54 % · 0 MPa ≈60 사이클에 중단 (`Fig. 6c`); 4 → 1 MPa 전환 시 감쇠 기울기 ≈2배 (`Fig. S15`).
> · 논문 인용값: Na 항복강도 **0.19–0.28 MPa** (ref 50, Wang et al. *Materialia* 2020) — 이 논문은 측정하지 않았다.
>
> **★ DEM 쪽에 닿는 곳.**
> ① **경계조건 종류가 우리와 반대다** — 우리 DEM 압밀·박리는 **하중 제어**(P 고정)인데 이 실험은 **간극 고정**이라 압력이 출력이다. 문헌 "적층압 X MPa" 를 가져올 때 **지그 종류를 먼저 적고**, 정간극이면 명목값이 아니라 **판독 띠**를 쓴다. 이 논문은 그 차이가 −17 %(휴지 이완)·+30 %(1 MPa 셀)까지 간다는 실측 예다.
> ② **호흡의 부호는 두께 수지로 설명된다** — ✎ 충전당 Li 석출 ≈+3.5 µm (0.73 mAh cm⁻²) vs 양극 Li₂S → S 수축 ≈−1.65 µm ⇒ 순 ≈+1.9 µm (우리 추정, 기공 흡수 무시). 충전 때 압력 상승과 부호가 맞는다. ⚠ ΔP 크기는 **지그 + 적층 컴플라이언스**가 정하므로 재료 강성으로 읽지 않는다.
> ③ **두 셀 모두 ΔP/P ≈11–13 %** (✎ `figure-read`) — 정간극에서 ΔP 가 평균 압력에 대략 비례한다는 관찰이다. 거친 표면 접촉(Greenwood–Williamson 계열)에서 적층의 접선 강성이 하중과 함께 는다는 그림과 양립하지만, **두 점 · 로딩 다름 · 지그 강성 미상**이라 가설 수준이다 — DEM 대조 표적으로 쓰지 않는다.
> ④ **포화 압력이 낮다** — HF 절편의 대부분이 0 → 1 MPa 에서 줄고 1 → 4 MPa 는 거의 평탄하다. 연성 Na(항복 0.19–0.28 MPa, 인용)가 1 MPa 이하에서 접촉을 채운다는 그림과 양립한다. 우리 운전압 범위(이 파일 머리말 "3종 압력 구분"의 ~5–70 MPa)보다 **한 자릿수 아래에서 이미 포화하는 계면**이 있다는 사례다 — 단 그 계면은 **연성 금속 집전체**이지 SE|양극 입자 접촉이 아니다.
> ⑤ **휴지 중 이완의 귀속이 열려 있다** — 논문은 지그 이완으로 돌리지만 **50 µm Na 박의 크리프**(상온 T/T_m ≈0.80)와 분리하지 않았다. MPM(소성·크리프 금속층) 쪽 질문으로 넘길 수 있다.
>
> **⛔ 인용 금지 / 한정어**
> · **"1 MPa 에서 70.54 %"** 를 1 MPa 성능으로 인용하지 말 것 — 실측 띠 ≈1.2–1.4 MPa(평균 ≈1.3). "4 MPa" 도 ≈3.2–3.8 MPa 띠다.
> · **ΔP(호흡 진폭)를 재료 물성으로 인용 금지** — 지그 컴플라이언스 의존.
> · **HF 절편 = SE 벌크 + 복합양극 + 두 계면의 합** — Na 계면 접촉저항으로 단독 인용 금지. 등가회로 적합값은 논문에 없다.
> · **90 °C 결과(`Fig. S12`)를 Na 소성 변형 기전의 근거로 쓰지 말 것** — 자기 `Fig. S8` 의 Li–Na 공정(✎ ≈360 K ≈87 °C) 위이고 Na T/T_m ≈0.98 이다.
> · **n = 1** — 반복 셀·오차막대가 없고, 같은 4 MPa 조건에서도 셀마다 초기 추세 부호가 다르다(`Fig. 5e` ≈+17 % vs `Fig. S15` ≈−7 %, `figure-read`).
> · **frame[4]**: 대조 표적이지 보정 표적이 아니다 — 우리 DEM 모수를 이 압력 곡선에 맞추지 않는다.
> 상세: digest §7g · §5.7 · SE 축 대조는 `comparison_vs_ours.md` §J-44.

### I-8. `liu2026_li4sns4_mediator_low_barrier_li2s` — (곁가지 · DFT **분자** 흡착) 황화물 분자–그래핀 결합에너지 — **W_ad P2 의 기준점이 아니다**, 자릿수 대비 한 줄만

> **무엇을 주나.** VASP-PAW · PBE + *"DFT-D"*(Grimme 2010 D3 원전 인용 → zero-damping 추정 · 3체 미기재) · 520 eV · 스핀 · k 2×2×1 · **무결함 그래핀 1장** 위에 **분자 1개**: S₈ **−0.74** · Li₂S₂ **−0.51** · Li₂S **−0.46 eV/분자** — 같은 설정의 Li₄SnS₄ 슬랩 위는 −0.99 · −2.59 · −2.99 eV/분자 (본문 p.3 · `Fig. 1d` · `Fig. S5`). 흡착에너지 **정의식·기준 상태·그래핀 셀 크기·진공·흡착 자리·쌍극자 보정 전부 미기재**, 배치 1개.
>
> **★ DEM 쪽에 닿는 곳 (하나뿐).**
> ① **같은 설정 안의 자릿수 대비** — Li₂S 분자 기준 황화물 표면 대 탄소 ≈ **6.5 배**(✎ 2.99/0.46). DEM 요청서의 *"저 ≲ 0.3 / 고 ≳ 1 J/m² 구간"* 에서 LPSCl\|흑연(P2)을 **저접착 쪽으로 예상할 정성 근거** 하나가 늘어난다 — 방향만.
>
> **⛔ 인용 금지 / 한정어**
> · **J/m² 로 옮기지 않는다** — 분자 하나라 접촉 면적이 없다. Codex BW 가 우리 V3/V4 조각에 대해 *"투영·셀 면적으로 나눠 0.10 J/m² 를 옮기는 것은 불허"* 한 것과 같은 이유.
> · **P2 대조 잡(control)으로도 쓰지 않는다** — 셀·진공·자리가 미기재라 우리가 재현해서 어긋나도 원인을 못 가른다. 흑연 대조는 이미 **이상 ABAB 벽개 0.39 ± 0.02 J/m²** 로 정해져 있다(`kb/projects/wad_lpscl_agc_vgcf_plan_2026_09_23.md` §0′).
> · **D3 형식이 우리와 다를 수 있다** — 우리 헤드라인은 **PBE+D3(BJ) 2체 · ATM 별도**(`D-2026-09-23-wad-d3-twobody-atm-separate`, active).
> · 고립 기체 분자는 배위 불포화라 반응성이 과대하다 — **G_c(I-1 · I-3)와는 물론, 우리 DFT W_sep 과도 같은 줄 금지.** 그래핀 1장 ≠ 흑연(0001) 기저면.
> 상세: digest §7c-1 · SE 축 대조는 `comparison_vs_ours.md` §J-46.

### I-9. `zhang2026_xct_dem_cathode_calendering_peel_calibration` — (DEM 선례) 입자–집전체 bond 강도를 **피크 응력 한 점**에 보정 — **강도 보정이지 G_c 보정이 아니다**

> **무엇을 주나.** NMC111 : C65 : PVDF = 96:2:2 액체계 LIB 양극을 Ø 12 mm 로 떼어 양면에 순간접착제 → 만능시험기로 당겨
> (모식 = **수직 인장 pull-off**, 본문 용어 = peel, 각도 미기재, 0.01 m min⁻¹, 3회) 피크 **0.0347 ± 0.0032 MPa** 를 얻고,
> DEM 의 입자–Al bond 강도(linear parallel bond, λ̄ = 2)를 반복 보정해 **σ̄_Particle-Al = 7.2 × 10⁴ Pa** 로 피크 **0.0349 MPa** 를 맞췄다 (stated).
>
> **★ 우리 축에 닿는 곳 셋.**
> ① **피크 강도 ≠ G_c** — 실험 곡선은 오목(소산), DEM 은 직선 후 취성 파단. 피크는 맞아도 **곡선 아래 면적이 다르고**, 시간축이 무차원이라
>   G_c 는 원리적으로 안 나온다 ⇒ 우리 DEM 박리는 **피크 응력 · G = (F/b)(1 − cos θ) · 파괴 위치**를 함께 기록해야 대조가 선다
>   (이 절 전제 *"W_ad ≠ G_c"* 에 한 층 추가: **"피크 강도 ≠ G_c"**).
> ② **식별성** — 인장 파단력 ∝ σ̄·λ̄² ⇒ 한 점 보정으로 σ̄ 와 λ̄ 를 가르지 못한다. 우리 sjkr/bond 보정 때 **무엇이 식별되는지**를 먼저 적는다.
> ③ **설계상 최약 고리** — σ̄_Particle-Particle / σ̄_Particle-Al = 3.6 × 10⁷ / 7.2 × 10⁴ = **500** (derived) ⇒ 박리가 계면에서 나도록
>   모델이 강제돼 있다. 그 모델에서 **파괴 위치는 출력이 아니라 입력**이다.
>
> **⛔ 인용 금지 / 한정어**
> · **박리값 내부 불일치** — 같은 쪽에 *"0.17 ± 15 % MPa (~200 MPa 압연 전극)"* 와 *"0.0347 ± 0.0032 MPa"* 가 둘 다 실험값으로 나온다 (≈ 4.9배).
>   정본 `sangros2020_lib_electrode_dem_mech_elec_ionic` 의 NMC 코팅 pull-off 접착강도는 ≈ 1.78–2.78 MPa (그 카드 digitized, 다른 전극·방법) ⇒ **절대값 인용 금지**.
> · 액체계 LIB · PVDF · Al 박 — 황화물 SE · Ag–C 인터레이어로 값 이식 금지.
> · **frame[4]**: 이 값은 **그들 실험에 대한 그들 보정**이다 — 우리 보정 표적이 아니다.
> 상세: digest §3.4 · §8 ③ · §12 D6.

### I-10. `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` — ([우리 그룹] · 인접 축 · 점착 정량 없음) **Ag–C 인터레이어 + 다공 CNF 층** — 스택 20 MPa 위 operando 하중 셀 ΔP 가 면적 용량에 비례 · I-7 과 같은 '볼트 틀 · 압력이 출력' 꼴

> **무엇을 주나.** NCM811 ‖ LPSCl ‖ Li (PEEK Ø 13 mm · 볼트 틀 + 하중 셀 · 분해능 0.01 MPa · 스택 20 MPa · 45 °C · 0.2C · *Adv. Energy Mater.* 2026, e71816): ΔP **1.1 / 1.8 / 2.4 MPa** (2.3 / 3.5 / 4.9 mAh cm⁻² · 충전 때 상승 / 방전 때 하강 · 4.9 셀만 ≈128 번째 단락).  Ag–C (Ag 60 nm : 카본블랙 35 nm = 1 : 3 · PVDF 8 wt% · **450 MPa** 공압착) 위에 다공 CNF 층 (Pyrograf-III 기상성장 CNF · 18.5 µm · 기공 71 % · **150 MPa** 로 붙임) → ΔP **2.3 → 1.6 MPa** · Ag–C 만 2.3 · CNF 만 ≈2.3 · 파우치 3 × 3 cm² **2 MPa** 250 사이클 92.0 vs 80.8 % · 1 MPa 도 35 사이클 운전.  모델 둘 = 2D 평면 변형 선형 탄성 FE (LPSCl E 22.1 · ν 0.33 · 아래 경계 u_y = β·h_Li·f(x) · β 0.003 · 위 −20 MPa) · 2D phase-field (Stokes + 대류 Cahn–Hilliard · Li = Coble 크리프 점도 뉴턴 유체 · SOC 58 % 에 호스트 기공 다 참 · 계면 압력 33.2 MPa).
>
> **★ DEM 쪽에 닿는 곳.**
> ① **I-7 과 같은 꼴의 둘째 실측 사례** — 볼트로 죈 틀에서 압력은 출력이다.  ΔP ÷ 치밀 Li 두께 ≈**0.1 MPa µm⁻¹** · ΔP/P ≈5.5–12 % (✎ 카드 산술 · 이 틀 한정).  우리 언로딩 · 스택 단계에서 판 경계조건 (하중 고정 ↔ 간극 고정) 을 등록할 때 I-7 과 나란히 적는다.
> ② **점착은 정성 관찰 둘뿐** — *"the stainless-steel (SUS) foil spontaneously delaminated from the Ag–C layer owing to the stronger adhesion between Ag–C and the SE layer"* (450 MPa 뒤) · Ag–C 없이 CNF 만이면 *"insufficient interfacial contact between the sulfide SE and the porous CNF layer"* 로 Li 가 계면에 ≈26 µm 층으로 모인다.  G_c · W_ad 숫자 없음 ⇒ I-1 의 G_c(P) 대조 표적이 아니라 **'어느 계면이 약한가' 의 순서 관찰** 하나 (Ag–C\|SE > Ag–C\|SUS).
> ③ **층마다 다른 압력** — 치밀 층 450 MPa → 다공 층 150 MPa (*"independent pressure control"*).  우리 DEM 박리 시험 등록에 '어떤 압력으로 누른 계면인가' 칸을 둔다.
>
> **⛔ 인용 금지 / 한정어**
> · **ΔP 를 재료 물성으로 인용 금지** — 상대값 · 틀 순응 · 양극 수축이 섞인 합 (I-7 과 같은 이유).
> · **FE 응력 (첨두 σ_yy 4.6 / 43.3 / 110.8 MPa) 의 절대값 인용 금지** — 측정 아닌 효과 인자 β 에 비례 (S6) · 본문과 S6 의 95 백분위가 5–10 MPa 다르다.
> · **E 22.1 GPa 를 Pustorino 2025 값으로 옮기지 않는다** — 그 논문의 인용 (Ref. S1) 과 달리 정본 `pustorino2025_…` 표 3 에 22.1 이 없다 (48H 29.0 · ν 0.33).
> · n = 1 · **frame[4]**: 대조 표적이지 보정 표적이 아니다.
> 상세: digest §0 · §3-2 · §3-3 · §3-5 · §3-7 · §7.

> 2026-10-13 추가 — `johnson1971_jkr_surface_energy_contact_elastic_solids` — W_ad (열역학 접착일) 의 접촉역학 정의 원전: JKR 의 γ = 두 표면 합 = W.  실용 박리 인성 G_c 와 같은 양 아님 (I 축 규약 그대로).

> 2026-10-13 추가 — `lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode` — Li/Cu 밑층이 SBR 프라이머를 대신: 박리 ≈3.45 vs ≈3.85 gf/mm [판독, 시험 기하 미기재] · MD 접착 −1.39 vs −0.89 eV (계당 · 면적 정규화 없음 · 비반응 COMPASS → 실측 LiF 생성 반응 미포함) → W_ad · G_c 어느 쪽에도 넣지 않는다.

> 2026-11-12 추가 — `taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode` — **G_c 계보 정리**: 이 논문의 LPSC G_c **2.785 J m⁻²** (Table 1 · 인용 McGrogan 2017) 와 우리 접촉 원장의 Bucci **2.8 ± 1.8 J m⁻²** 는 둘 다 `mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation` 의 70Li₂S–30P₂S₅ **유리** K_Ic 0.23 MPa·m^½ · E 18.5 GPa 에서 K²/E 로 나온 값이다 (그 카드 산술 2.86) → **독립 앵커 둘이 아니다** · argyrodite 의 측정 파괴 인성은 이 사슬에 없다.  NMC–SE **계면 G_c 1.0 J m⁻² 는 출처 없는 가정** (무압 0.1 C 에서 0.2 / 1.0 / 2.0 → 용량 145.6 / 150.7 / 185.8 mAh g⁻¹ [판독] = 1 ↔ 2 사이 문턱) · NMC G_c 2.5 (Lim 2017 · 원문 미확인) · AT-1 문턱 풀이가 균열당 1.326 G_c 를 소산 (원문 식 37) 하므로 입력 G_c 와 실효 인성이 다르다.  I 축 규약 그대로: 이 G_c 는 균열 전파 저항 (phase-field 입력) 이지 W_ad (열역학 접착일) 가 아니다 — 같은 표에 넣지 않는다.


### I-11. `seymour2021_void_suppression_interfacial_adhesion_vacancy_transport` — ★★★ (DFT · ⛔ G_c 아님) **Li 친화성 → 공극 억제의 판정식 원전** — W_ad 보고서 7 절의 *"W ≥ 2γ_Li 면 θ = 0°"* 가 왜 2γ 인가

- **무엇**: 결합 끊기 모형으로 계면 층 Li 공공과 금속 속 공공의 에너지 차를 ΔE = (σ_m − W/2)/ρ 로 쓰고, W = 2σ_m (Young–Dupré θ = 0°) 을 공공 편석의 부호 전환점으로 세웠다. 정합 12 계 DFT 로 검증 (✎ MAD 0.071 eV · 부호 11/12).
- **점착 트랙에 주는 것 셋**: ① **친Li (θ < 90°) ≠ 공극 억제 (θ = 0°)** — γ-Li₃PO₄ 74° · Li₃P 71° 는 친Li 인데 공공이 계면에 모인다 ② **γ_Li 는 같은 면 · 같은 변형 · 같은 범함수 · 같은 이완 기준** — 변형만으로 σ_m 이 0.419–0.472 J m⁻² 로 움직여 문턱이 ±6 % 흔들린다 ③ **비정합이면 최약 자리가 판정** — 평균 W 가 맞아도 약한 자리가 자유면보다 공공을 더 잘 잡는다.
- **DEM 쪽 쓰임**: Li 증착 · 공극 모델에 Li–벽 접촉각 입력이 있으면 `Table S6` 의 θ 열이 문헌 앵커다 — 단 **0 K · 고체 · 변형셀로 낸 지표**라 녹은 Li 접촉각과 같은 양이 아니다 (보고서 7 절이 이미 그은 선).
- **금지**: G_c 와 같은 줄 · 우리 W_sep 와 같은 표 · Yang 압력을 이 논문에서 가져오기 · Ag · 탄소 값으로 쓰기 (이 논문에 없다).

### I-12. `yang2021_flat_li_stripping_lithiophilic_interface_design` — (인접 축 · DFT W_sep · G_c 아님) **Young–Dupré 친/소 Li 의 원자 기전 원전 — W 가 아니라 계면층 진입 장벽이 공극을 메운다**

> **무엇을 주나.** VASP PAW-PBE (vdW 없음 · Γ) Li(001)/Li₂O(110) · Li(001)/LiF(001) 층별 공공 형성 + NEB → KMC. W_sep Li₂O 1.11 · LiPON 0.64 · Li₂CO₃ 0.30 · LiF 0.28 J m⁻² · θ ∼0° / 108.7° (γ_Li 미기재 · 역산 ≈ 0.41).
> **★ 우리 축에 닿는 곳.** ① W 보고서 §7 Young–Dupré 규칙 (θ < 90° 친Li · W ≥ 2γ_Li 완전 젖음) 의 외부 사례 — 단 논문은 90° 문턱을 명시하지 않는다 · ② γ_Li 를 같은 셀 · 같은 변형으로 적어야 하는 이유 (안 적어서 역산 · `[Wang22Res]` 0.46 과 10 % 차 → θ ≈ 90° 판정이 뒤집힘) · ③ 공극 모델 입력은 θ 가 아니라 계면층별 장벽 (`Fig. S9` Test 1).
> **⛔ 인용 금지 / 한정어.** DFT W_sep 를 G_c (I-1 · I-3) 나 우리 PBE+D3 W 와 같은 줄에 두지 않는다 · J_C 는 SEI 수송 없는 KMC 상한 · Li₂O 친Li 는 (110) 면 한정 (`[Wang22Res]` (111) 0.32–0.36 J m⁻² 는 소Li 쪽).

### I-13. `yang2021_atomistic_li_stripping_plating_interface_md` — ★★★ Li|SE 박리 공극 · 도금 들뜸의 **원자 (W, P) 안정 지도** — **W_ad 부류 (분리일 · 모형 손잡이)** 라 G_c 행 (I-1 Liao 등) 과 같은 줄 금지 · 임계압은 MD 속도값

> **무엇을 주나.** P_c(W): 도금 W ≳ 0.4 무압 · 박리 W 0.6 → 0.85 에서 325–350 → 20–30 MPa · 0.85–1.4 평탄 20–30 · ≥ 1.8 무압 (`Fig. 5` 마커 회수 · 국부 1.6 nA nm⁻² · 300 K · 소형 셀 · 점마다 1 런).
> **★ 우리 축에 닿는 곳.** ① DEM 박리 시험 대조로는 **경향만** (P_c(W) 단조 감소 · 박리 경계가 도금보다 높은 W) — 절대 MPa 는 국부 10⁵–10⁶ A cm⁻² · ns 의 값. ② 이 논문에서도 P 는 Li 크리프를 통해서만 들어간다 — '적층압은 원자 W 가 아니라 DEM 층의 변수' 라는 §I 전제와 같다. ③ 압력만으로는 공극이 느리게 닫힌다 (`Fig. S8` · 100–400 MPa · 40 ns 에 다 못 닫음) — DEM 에서 '압력이 즉시 접촉을 회복' 가정 금지.

### I-14. `sharafi2017_llzo_surface_chemistry_li_wetting_interfacial_resistance` — ★★ Li|X 점착 일 → 젖음각 (Young–Dupré) 의 DFT · 실측 대조 선례 — G_c 가 아니다
- 양: DFT (PBE) W_ad (Li|LLZO 0.667 · Li|LiOH 0.191 · Li|Li₂CO₃ 0.096 J m⁻²) + 녹은 Li 접촉각 (95–146°) — 박리 · 파괴 에너지 (G_c) 와 다른 부류.
- 옮길 것: σ_Li 를 같은 방법 · 같은 Li 면으로 (Li(001) 0.452 J m⁻²) · registry 강체 탐색 → UBER → 이완 → θ · 순서 비교로만.
- 옮기지 않을 것: 절대 θ (이완 단계에 ≈25° · σ_Li ±10 % 에 ±10° 흔들림) · '≈15 % 잔류' 설명.
- DEM 쪽: Li–벽 접촉각 같은 입력이 필요하면 이 논문의 순서 (깨끗한 산화물 > 수산화물 > 탄산염) 를 정성 근거로만 쓴다.

### I-15. `wang2019_li_se_interface_dynamics_stack_pressure_current_density` — (인접 축 · 점착 정량 없음 · ⛔ **Li | LLZO**) 박리 쪽 공극의 **임계 적층압 σ_crit(j)** + Li 크리프 균형식 — **그 식은 실측의 전류 의존을 못 맞춘다**

> **무엇을 주나.** Li | Ta-LLZO | Li 대칭셀을 Instron **하중 제어** 로 3.2 → 0 MPa (0.4 MPa · 5 h 단) 내리며 단방향 박리 (*Joule*, 3, 2165 (2019)). 임계 적층압 **0.4 / 1.2 / 2.0 MPa @ 0.1 / 0.2 / 0.4 mA cm⁻²** (0.05 는 0.4 MPa 까지 폭주 없음 · 'loosely defining' · n = 1) · 발산 한 단 앞에 완만한 전조 (`figure-read`: 0.8 / 1.6 / ≥2.4 MPa 단) · 0.4 mA cm⁻² 는 3.2 MPa 첫 단부터 (E−E₀)/E₀ ≈0.8. Ni 측면 기준전극: 분극은 **박리 전극만** (20 h 까지 WE +0.11 V vs CE −0.003 V · `Fig. S2`). 임계압 위 2.4 ↔ 1.2 MPa: R_ECR ≈45 ↔ ≈255 Ω cm² 가역 (`Fig. 3C` · 외삽 비중 큼). 양방향 0.4 MPa · 0.35 mAh cm⁻²/반주기: 반주기 끝 갈고리 +9 mV 에 포화 (`Fig. 6`).
>
> **★ DEM · 연속체 쪽에 닿는 곳.**
> ① **경계조건이 우리와 같다 (하중 제어)** — I-7 의 정간극 지그와 반대. 이 편의 적층압은 명목값을 그대로 써도 된다 (그림 계단은 명목보다 ≈0.05 MPa 낮다 — 무시 가능).
> ② **1차 크리프 균형식 (ε̇_j = jM/(ρFl₀) vs Aσ^6.6 e^(−Q/RT)) 은 σ_crit(j) 를 재현하지 못한다** — ✎ 우리 재계산 (`Table S1` · 298 K 가정) σ⋆ = 0.97 / 1.08 / 1.20 / 1.33 MPa ∝ j^0.15 vs 실측 ≈ j^(0.8–1.2). 또 `Fig. 8` 의 크리프 점은 아래 축 라벨보다 한 단 위 압력의 값이라, 본문의 '0.1 mA cm⁻² · 0.4 MPa 일치' 는 라벨 읽기의 산물이다. ⇒ 우리 모형이 m 6.6 + 명목 적층압으로 이 표를 못 맞춰도 모형 실패로 읽지 않는다 — 설명해야 할 것은 **겉보기 지수 ≈1** (선형 공급 · 국소 응력 · 누적 손상).
> ③ **A = 9 × 10⁻⁴¹ 은 물성이 아니라 마찰 · 배럴링 감쇠 10⁻⁴ 를 곱한 모형 매개변수** — σ⋆ 가 감쇠 가정에 끌려간다 (0.1 mA cm⁻²: 없음 0.28 → 10⁻³ 0.79 → 10⁻⁴ 1.08 MPa). 크리프 입력은 원전 (`masias2019_li_metal_elastic_plastic_creep_properties` · LePage 2019) 에서.
> ④ **σ_crit 은 j 만이 아니라 반주기 용량 · 누적 박리의 함수** — 단방향은 발산까지 17–42 µm 를 벗겼고, 양방향 1.7 µm/반주기는 임계압의 ⅓ 에서도 포화한다. 압력과 시간 (누적 박리) 이 같이 움직이는 프로토콜이라 둘을 가르지 못한다.
> ⑤ **점착은 두 자리에서 반대 방향** (논문 서술의 우리 정리 · 정량 0): Li | 기판 마찰 · 점착 → 크리프 공급 ↓ (공극 ↑) · Li | SE 접촉 · 점착 회복 → 공극 ↓. W_ad 보고서 7 절의 W(Li | 표면) 는 어느 계면의 값인지 먼저 적는다.
>
> **⛔ 인용 금지 / 한정어**
> · LLZO 값 → LPSCl 이식 금지 (LPSCl 은 Li 와 반응 · SEI). LPSCl 짝은 `shi2026_argyrodite_stack_pressure_viscoplastic_deformation` · Kasemchainan 2019 (카드 없음 → 2026-11-24b 에 `kasemchainan2019_critical_stripping_current_dendrite_on_plating` · I-25).
> · σ_crit 은 '0.4 MPa 단 · 정성 판정 · n = 1 · 단방향 5 h 단 · 750 µm Li · 170 °C 열처리 계면' 조건부.
> · `Fig. 8` '0.4 MPa 에서 모형 일치' 인용 금지 · Ȧ/A₀ 를 면적 손실 속도로 인용 금지 (유도식 없음 · 단위 의문) · R_ECR 을 정량 입력으로 쓰지 않는다.
> · frame[4]: 대조 표적이지 보정 표적이 아니다.
> 상세: digest §3b · §3f · §5.11 · §10.

### I-16. `masias2019_li_metal_elastic_plastic_creep_properties` — (인접 축 · 점착 정량 0) **Li 금속 자체의 탄성 · 항복 · 크리프** — 공극 · 적층압 모델의 Li 쪽 입력 원전 + 'Li 항복 ≈0.8 MPa' 2 차 인용의 원전

> **무엇을 주나.** 실온 다결정 Li (≈26 °C · T/T_m 0.66): 펄스-에코 **E 7.82 · G 2.83 · K 11.07 GPa · ν 0.381** · 인장 0.2 % offset **σ_y 0.73–0.81 MPa** (1.2 × 10⁻³ s⁻¹) · 인장 정하중 0.2–0.6 MPa → **n = 6.56** · 압축 정하중 0.8–2.4 MPa (AR ≈2 · 광유 윤활) 은 barreling 으로 속도가 시간에 따라 감소.
>
> **★ 우리 축에 닿는 곳.** ① 우리 DEM (강체 구) · MPM (SE J2) 에는 Li 크리프 · 공극 물리가 없다 (`tron2023` L191) — Li 를 넣게 되면 digest §7b 가 입력표 (E · ν · n · 카드 재회귀 A′ = 7.73 × 10⁻³ s⁻¹ MPa⁻ⁿ) ② 실온 Li '항복' 은 그 속도의 크리프 유동 응력이다 (카드 산수: 법칙이 1.22 × 10⁻³ s⁻¹ 에서 0.755 MPa · 문헌 다결정 항복 셋도 ±25 % 안) → 속도 무관 항복 상수 대신 점소성 법칙 ③ 압축 `Table S2` 는 구성 법칙이 아니라 **구조 응답의 검증 표적** (시각 고정 겉보기 지수 −1.4) ④ W_ad 보고서 §7: `Fig. 10` = 점착/마찰 → Li 안 정수압 → 단락 방지 (개념 · 정량 0) · γ_Li 없음.
>
> **⛔ 인용 금지 / 한정어.** · 실온 한 점 (Q_c 없음) · 항복 SS/PE 짝 불일치 (범위로만) · `Fig. 3` '진' 응력 (압축 부호 오류) · `Fig. 7` D 인쇄값 · '마찰 · 점착이 Li 변형률 속도를 10³–10⁴ 배 낮춘다' (Wang 2019 *Joule* 의 외삽 · 기하 포함 — 이 논문 데이터 안은 부과 속도 대비 10²–10²·⁷) · 우리 W 와 같은 줄 금지 (이 논문의 '점착' = 계면 전단 · 마찰 뜻).

### I-17. `wang2020_lithium_free_insitu_plating_llzo` — (🏷 Jeff Sakamoto 공저 · ⚠ LLZO 산화물) **CC/SE 확산 접합 계면의 실용 박리 (G_c 부류) + in situ Li 핵생성의 '계면 여는 일' 틀**

> **무엇을 주나.** LLZTO 2 mm 펠릿 · Cu/Ni 박 900–1100 °C 확산 접합 · 0.05 mA cm⁻² · ≈4 MPa · 25 °C 에서 Li 를 CC/LLZO 계면에 5 mAh cm⁻² 까지 도금 (*Nat. Commun.* 11, 5201 (2020)). 90° peel (실측 박리각 Cu 81° · Ni 45°) → 저자 W_adh,CC·LLZO **1–10 J m⁻²** (박리 팔 소성 일 Q 를 모형으로 뺀 값 · σ_Y·E 입력 미기재 · "upper bound"). 소성 보정 전 상한 G = P(1−cos φ) = **Cu ≈69 · Ni ≈32 J m⁻²** (✎ digest §6-2 · Fig. S4 평균선 판독).
>
> **★ 우리 축에 닿는 곳.**
> ① **식 (1) W_open = W_adh,CC·SE − W_adh,Li·CC − W_adh,Li·SE** — 새 계면 두 항을 논문은 0 으로 두었다 → **우리 DFT W (Li|CC · Li|SE) 가 들어갈 자리** (W_ad 보고서 §7 · 값은 보고서에만).
> ② 고전 장벽 산술 (✎ digest §6-3): 처녀 계면 균질 핵생성은 mV 과전압에서 불가 (η 4.6 mV · W ≥ 0.1 J m⁻² → ΔG* ≥ 90 eV) → 핵생성 = **기존 계면 공극 가장자리의 Li 젖음** 문제 (Fig. 3a 계면 공극 ≈47 % · 픽셀 판독).
> ③ DEM · 연속체 입력: 적층압 4 MPa · Li σ_Y <1 MPa (인용) · **1 mV ≈ 7.4 MPa** (V̄_Li/F) · 핵 ≈10 mm⁻² · ≈100 µm · 피복 15 % → ≈50 % → 합체 ≈1 mAh cm⁻² · 탈리 공극 5–10 µm · 정전류 CE 0.955 → 0.932 (탈리 0.05 → 0.3 mA cm⁻²).
> ④ 검증 표적 (보정 아님): 옆성장 동안 도금 전위 크기 ≈6 mV 감소 (Fig. 4g 벡터 판독) vs 고립 원판 수축 저항 추정 1–4 mV (✎ digest §6-5).
>
> **⛔ 인용 금지 / 한정어**
> · 1–10 J m⁻² 는 **G_c 부류 · 재현 불가** (SI 식 S2 그대로면 Cu ≈30–60 · Ni ≈9–24 J m⁻² — 박 물성은 우리 가정) · DFT W_ad 와 같은 줄 금지 · liao2025 (탄소/LPSCl Γ 9–41) 와 같은 자릿수라는 것까지만.
> · **LLZO 계** — 900–1100 °C 확산 접합은 황화물에 불가능 (황화물 CC/SE 는 상온~온간 압착) · LLZO 는 Li 와 안정, LPSCl 은 반응.
> · CE ≈99 % 는 1.8 V 정전압 포함 · 풀셀 CE ≈100 % 는 Li 저장분 위 · frame[4]: 대조 표적이지 보정 표적이 아니다.
> 상세: digest §6-2 · §6-3 · §6-5 · §7a · §11.

### I-18. `fuchs2023_cu_llzo_anode_free_li_growth_modes` — (인접 축 · 점착 정량 없음 · ⚠ LLZO 계) 무음극 Cu|LLZO 첫 충전 Li 성장 — 핵 자리 = CC–SE 직접 접점 · 무압에서 계면 ≈2 µm 벌어짐 · CC 관통 문턱 400 nm–5 µm

> **무엇을 주나.** operando SEM (W 탐침 · FIB 패치 ≈150 µm² · 0 MPa · 25 °C): 100 nm Cu 위 16 µAh cm⁻² 에 핵 밀도 ≈7 → ≈61×10⁶ cm⁻² (50 → 1000 µA cm⁻²) · 투영 덮임 ≈12–17 % (카드 산술) · 10 µm Cu 박 단면에서 Li 는 Cu–LLZO 직접 접점에서 핵 → 계면이 ≈2 µm 벌어짐 (100 µA cm⁻² · ≈97 µAh cm⁻²) · 500 µA cm⁻² 는 SE 안 Li · 100 / 400 nm Cu 관통 · 5 µm 막 / 10 µm 박은 관통 없음 · R_int 630 → 105 Ω cm² (2 MPa · figure-read).
> **★ DEM 쪽에 닿는 곳.** ① 핵 자리 = 접촉점 (DEM 접촉망 출력 → 무음극 핵 모델 입력) · ② 모드 (i) 위스커 = CC–SE 계면이 Li 성장으로 열림 → CC–SE 분리 기준 (G_c 류) 이 모드를 가르는 변수 · 값은 이 논문에 없다 (같은 계 Wang 2020 의 박리 점착은 그 digest 에) · ③ CC 막 강성 문턱 (400 nm–5 µm) — Ag–C · CC 를 막으로 넣을 때의 차수.
> **⛔ 인용 금지 / 한정어.** LLZO 수치를 LPSCl 로 옮기지 않는다 · 'coverage 증가' 로 인용하지 않는다 (덮임은 거의 그대로) · 펄스 '≈3 배' 는 n = 1 · 핵 밀도는 척도에 따라 다르다 (같은 50 µA cm⁻² 에서 Wang 2020 ≈10³ cm⁻²) · frame[4]: 대조 표적이지 보정 표적이 아니다.

### I-19. `lu2026_li_ag_interface_thermodynamics_kinetics` — ★★★ (DFT·MLIP · ⛔ G_c 아님) **Li 금속|Ag 계면 W_ad 의 첫 문헌 앵커** — 보고서 7 절 (Li 친화성) 의 입력과 함정

> **무엇을 주나.** VASP-PBE (vdW 없음) + MACE-MP-0 (medium · 미세조정 없음). Ag(111)·(100) 위 Li 6 방위. W_ad (eV/Å²): MACE FCC(111) 0.0919 · KS 0.0916 · NW 0.0898 · Pitsch = FCC(100) 0.0455 · Bain 0.0170 / DFT FCC(111) 0.093 · FCC(100) 0.106 (`Table 3` · p.4). 우리 환산 1 eV/Å² = 16.02 J/m².
>
> **★ 우리 축에 닿는 곳 셋.**
> ① **Young–Dupré** — 논문 γ_Li (`Table 2` · BCC 면 0.462–0.544 · J/m² 로 읽음) 로 우리 산수: DFT W ≥ 2γ_Li → θ = 0° (두 면 모두) · MACE (100) θ ≈ 59–75° · MLIP 이냐 DFT 냐가 (100) 의 젖음 판정을 바꾼다.
> ② **합금 구동력** — `Fig. 4` 첫 홉 ΔE figure-read ≈ −0.46 (111) · −0.17 (100) eV · W > γ_Ag + γ_Li → γ_int < 0 (부호 수준 · 우리 산수) = 섞이려는 계 → Ag 는 '젖음' 이 아니라 '섞임' 축 (7 절 ③).
> ③ **DFT vs MLIP** — 벤치마크 통과 뒤에도 (100) W −57 % — 우리 계면·종결별 같은-기하 확인 설계의 문헌 근거.
>
> **⛔ 인용 금지 / 한정어**
> · 이 W_ad 를 우리 W(PBE+D3 · 강체 W_sep · registry 평균) 와 같은 줄에 놓지 않는다 — 넷이 다르다. G_c (I-1 · I-3) 와는 더더욱.
> · "Li plates as FCC on Ag" · "(111) 이 (100) 보다 유리" (MACE 에서만) · "2 층부터 합금이 막힌다" (홉당 ≤ 6 배 · ps 규모) 는 옮기지 않는다.
> · `Table 2` 단위 표기 eV/Å² 는 J/m² 크기 — 원문 그대로 옮기지 않는다.

### I-20. `metzler2025_ag_particle_distribution_carbon_interlayer_anode_free` — ★★ Ag–C 인터레이어에서 **Ag 를 어디 두느냐가 Li 를 어디 쌓느냐를 바꾼다** — 계면 셋 (CC\|층 · 층 안 · 층\|SE) 중 어느 것이 벌어지나

> **무엇을 주나.** 분무 인쇄 Ag(~60 nm)/CB(Asahi F-200GS)/PVDF 22.5/67.5/10 wt% · 20 → ~13 µm (500 MPa) · 구조화 = Ag 87.5 % 를 CC 쪽 절반에. 열간(500 MPa · 200 °C) 3전극 · 2.5 mA cm⁻² → 5 mAh cm⁻² · 60 °C · 4 MPa 단면: 구조화 = **CC 위 ~20 µm Li + 층이 SE 쪽으로 밀림** · 비구조화 = **층은 CC 쪽 · Li 는 층↔SE**. 핵생성 과전압은 둘이 같다 (SS 대비 ~13 mV 덜 음).
>
> **★ DEM 쪽에 닿는 곳.**
> ① **계면 셋을 다 등록한다** — 그림 판독으로는 구조화에서도 Ag/CB 조각이 CC 에 남았다 (층 안 갈라짐 · 논문 언급 없음). I-1 (Liao) 의 "탄소\|SE Γ ≳ ≈10 J m⁻² 면 CC 쪽" 과 **같은 방향을 예측**해서 이 논문 자료로는 Ag 위치 효과와 점착 효과를 못 가른다 (점착 미측정).
> ② **층 압축** — 밀린 층이 압착 13 µm 의 1/4–1/2 (`figure-read ≈` 3–6 µm) 로 얇다 · 저자 *"spongy · compliant CB-rich region"* (측정 없음) → DEM 이 시험할 가설.
> ③ **다공도 미기재** — 원료 277.9 mg / 100 cm² 만 있고 부착 질량이 없다 → 훑는 변수.
>
> **⛔ 인용 금지 / 한정어**
> · **점착 · 응력 · G_c 수치 없음** — 대조 표적 아님 (대조 표적은 I-1 · I-3).
> · 석출 위치는 **열간 판독 셀 조건**과 함께 · 냉간 풀셀 (1 mA cm⁻²) 의 위치는 직접 본 적 없음.
> · 그림 판독 두께는 기울기 보정 미기재 · 스케일바 불일치로 ±30 % 이상.
> 상세: digest §3h · §4 · §6.6–6.9 · §7-3 · §7-4 · §10.

### I-21. `metzler2026_sputtered_ag_carbon_interlayers_anode_free` — ★★ Ag 를 스퍼터로 C 윗면에 고정하자 **Li 가 Cu | C 사이에 쌓이고 C 층이 SE 쪽으로 밀렸다** — 운전 중 처음 벌어지는 계면은 C\|Cu

> **무엇을 주나.** MTI 상용 탄소 코팅 Cu (C ∼1 µm · 압축 뒤 <1 µm) + 스퍼터 Ag ≈100 nm (C 윗면) ‖ Li₆PS₅Cl ‖ NMC83 (500 MPa 조립 · 4 MPa · 60 °C · *ACS Appl. Energy Mater.* 9, 9817 (2026)).  3 전극 핵생성 과전압 16.1 → 3.9 mV (2 mA cm⁻² · n 5) · 첫 방전 163 → 203 mAh g⁻¹.  단면: 충전 = Cu / Li (∼20 µm · Ag 희박) / C / LPSCl · 방전 = Cu / 공극 + Li 잔여 / C + Ag 덩어리 / LPSCl.
>
> **★ 우리 축에 닿는 곳.**
> ① **W 쌍 목록** — C\|Cu · Li\|Cu · Li\|C (리튬화) 가 운전 중 계면이다 · LPSCl\|Ag(111) 는 첫 충전 전만 대표 (그 뒤 SE 쪽 면은 LPSCl\|C · 방전 뒤 C 위 Ag 덩어리).
> ② **I-1 (Liao) 구도와 같은 방향** (탄소\|SE 점착이 크면 CC 쪽 석출) — 이 논문은 점착을 재지 않았다 (순서 관찰 · I-4 와 같은 처지).
> ③ **얇은 탄소 '껍질'** — 호스트 몫 ≲3 % [카드 산술] · Li ≈20 µm 가 <1 µm 층을 밀어낸다 → DEM 에서는 다공 호스트가 아니라 SE 에 붙은 막 + Cu 와의 약한 계면.  탈리 뒤 공극은 하중 해제로 넓어졌을 수 있다 (저자) — 언로딩 단계와 같은 꼴.
>
> **⛔ 인용 금지 / 한정어**
> · 점착 · 응력 · Li–Ag 상 · SEI 수치 없음 — G_c · W 대조 표적이 아니다.
> · 2D 기공률 18.5 % 를 DEM 입력 · 보정 표적으로 쓰지 않는다 (두께 2–3 배 감소와 질량 보존이 안 맞는다 · 저자도 신뢰성 한계 인정).
> · σ ≈1.6 mS cm⁻¹ 는 R1+R2 로 푼 값 — 물성으로 인용 금지 · 셀 n 3 · 5 · 2 · 오차는 std err.
> 상세: digest §0-1 · §3-4 · §3-5 · §8 · §10.

### I-22. `shi2026_argyrodite_stack_pressure_viscoplastic_deformation` — ★★★ **Li|LPSCl 계면 공극이 스택압 8 MPa 에서 '수 시간' 에 닫힌다** + LPSCl 점소성 상수 (입자 층 후보) · ⚠ 점착 · 젖음은 모델에 없다

> **무엇을 주나.** Li|Li₆PS₅Cl|Li (360 MPa · 60 °C 2 h · 1 µm · 상대밀도 85–89 %) · 8 MPa · 반주기 영전류 유지 0/12 min/1 h/5 h → cryo-FIB 공극 길이 ≈2 → ≈0.7 µm · 면적 분율 ≈14–16 → ≈2.3 % (figure-read · SI3 로 8 점 중 6–7 점 재현) · R_SEI+CT ≈11.4 → ≈9.9 Ω·cm² · CCD 최고 4.8 mA/cm² (무유지 1.8–2.4).
> LPSCl 나노압입 역해석 **Y_SE 0.35 GPa · ε̇₀ 10⁻⁵ s⁻¹ · n 4** (과응력 꼴 · E 22.1 · ν 0.30 문헌값 고정 · 20 mN 40–60 s 유지의 상대 깊이에 맞춤).
> 접촉 FEM (Li E 5 GPa · ν 0.3 · ε̇₀ 0.05 s⁻¹ · n 6.6 · Y₀ 1–16 MPa · **마찰 · 점착 없는 경접촉**) 은 Y₀ ≤ 2 MPa 면 완전 닫힘을 **수 초 (SI 하한 ms–µs)** 로 예측 → 실측 (수 시간) 과 어긋남 → 저자: Li Coble 크리프 (2.1×10⁴ s @ 8 MPa · d 100 µm) + SEI 경화 · 젖음 불량 (가설).
>
> **★ 우리 축에 닿는 곳 셋.**
> ① **W_ad 보고서 7 절 (점착과 공극) 의 실험 대조 표적** — 공극 크기 · 밀도 · 닫힘 시간의 원자료 (SI3) 가 있다. 저자가 '젖음 불량' 을 미해결로 남겼고 접촉 FEM 의 점착이 0 이라, Li|LPSCl W/γ_Li (젖음각) 가 들어갈 자리가 비어 있다 (⚠ 우리 쌍 목록에 Li|LPSCl 은 아직 없다 · 값은 싣지 않는다).
> ② **DEM 입자 접촉 항복 후보** — Y_SE 0.35 GPa (국소) ↔ 침대 겉보기 Y ≈0.13 GPa (Vickers HV ≈0.38 GPa 의 Tabor 환산 · 카드 산술) ≈ `lee2025_heckel_…` Heckel σ_y,eff 0.10–0.13 — §I-3 규율대로 입자 = 국소 · 침대 = 검증.
> ③ **'스택압 → 접촉' 의 시간 규모** — 속도 무관 소성이면 수 초 · 실측은 수 시간: 평형 접촉만 내는 모델은 t → ∞ 의 상한이다.
>
> **⛔ 인용 금지 / 한정어**
> · `Fig. 2D` (선 분율 ≈7 → ≈3.5 %) 는 Methods 정의로 SI3 에서 재현되지 않는다 (재계산 71/77 → 12/15 %) — 인용 금지.
> · `Fig. 5D` 12 min 도금 점 (≈13.7 %) 은 공개 데이터 (17.0 %) 와 다르다 · 닫힘 크기는 손 마스크 (`BW` → `BW_sparse`) 의존이 크다.
> · E 22.1 · ν 0.30 은 이 논문 측정이 아니다 (인용 = Abaqus 매뉴얼) — 같은 펠릿 공정의 겉보기 E 는 [Song25Mech] 4.7 GPa (I-3).
> · Y_SE · ε̇₀ · n 은 40–60 s · 20 mN · 상대 깊이 맞춤 — 스택압 (σ < Y) 크리프에는 쓰지 않는다 (식 1 은 0 을 준다).
> · Coble · SEI 경화는 저자 가설 (d = 100 µm · 벌크 σ 8 MPa 가정 · Coble 은 t ∝ d³/σ) — "기전 확정" 으로 쓰지 않는다.

> 🆕 (2026-11-24) **[Kazyak20Op] — 'Li 로 찬 균열' 의 operando 표적** (`papers/kazyak2020_li_penetration_ceramic_se_operando_microscopy.md` §6 · §11): 성장 속도 ∝ 전류 (균열 하나) · 문턱 · 되밀림 ≈3 µm · 같은 전하에 전진량 ≈1–27 µm (전류 분배 ≈15–35 % — digest 우리 산수) · spalling = 휘어 닫히면 들림으로 정지 · 분기 = 불순물 입자 · 균열 기하 = 표면 아래 얕게 누운 면 (가로 ≈450 · 깊이 ≲75 µm · figure-read). ⛔ 산화물 · 무압력 · 공칭 전류 — 값을 맞추지 않고 꼴만 재현 표적으로.

> 2026-11-24 추가 — `lee2022_thin_insitu_li_void_rewetting_llzo` — (인접 축 · 점착 측정 0 · ⛔ LLZO 한정) 얇은 (5–20 µm) in situ Li 벗기기의 두 제한 기전 (저전류 Li 고갈 · 고전류 계면 공극) · 압력 회복의 부분성 · 가열 다시 젖음 (170 °C · 1 MPa · 5 h) — 공극 모델의 **대조 표적** (LPSCl 보정 표적 아님). 값 · 조건은 digest §11 표 · 판정은 `comparison_vs_ours.md` §E [Lee22ThinLi].

> 2026-11-24 추가 — `kim2026_operando_void_detection_single_frequency_impedance` — (관측 대조 · 점착 값 0) Li₆PS₅Cl\|Li 박리 공극의 operando 신호 — 적층압 0.4 / 5 MPa 대조 · 공극 분율 φ → 임피던스 Z 의 1-D 식. 공극 모델의 출력 (접촉 분율) 을 측정 신호로 바꿀 때 쓰는 자리 · 판정은 `comparison_vs_ours.md` §E [Kim26Void].

> 2026-11-24 추가 — `sandoval2025_electro_chemo_mechanics_anode_free_ssb` — (관점 · 값 0 · 출처 지도) 무음극 전기-화학-역학 리뷰.  점착 축에 주는 것은 셋: ① W_ad 를 **반응 뒤 표면**에서도 내야 한다는 문헌 실례 (Cu₂O 는 DFT 로 친Li · 실측은 Li₂O 로 바뀌어 소Li · ref 25 = Yoon 2024 *ACS AMI*) ② `Fig. 2a` 의 K_c,SSE/CC (석출 가장자리 = CC|SE 계면 균열 선단) = 우리 DEM 박리 G_c 와 같은 부류의 자리 ③ 압력 층위 (제조 10–500 · 실험실 1–수백 · 실용 < 1 MPa).  W · G_c · Γ 숫자 0 건 → 대조 표적도 보정 표적도 아니다.

> 2026-11-24 추가 — `cicvaric2026_li_nucleation_ni111_cu111_anode_free` — (인접 축 · 점착 · 젖음 0 · 액체 전해질) Cu(111) · Ni(111) 위 Li 흡착 에너지 · 덮임 · 둘째 층 — W_ad 보고서 §7 흡착 지표의 금속 기준점이지 DEM 입력이 아니다. 표는 digest §7b · 판정은 `comparison_vs_ours.md` §J-91 [Cicv26NiCu].

> 2026-11-24 추가 — 🔧 방법 원전 · `chatterjee2025_diffuse_interface_metal_anode_void_model` — Na | Na-β″-alumina 2D grand-potential 공극 상장 (MOOSE · 코드 공개 3e44674): 계면 에너지 입력은 **γ = 0.22 J m⁻² 하나** (Materials Project 인용 · aux/금속 · 공극/금속 · aux/공극 공통) 이고 **금속 | SE 경계는 상장 밖의 날카로운 고정 경계라 W · 접촉각 칸이 없다** — 공개 입력의 `[BCs]` 에 상장 변수 조건이 없어 자연 경계 → θ = 90° → 암묵 W = γ (우리 추론). 우리 W 를 쓰려면 젖음 경계조건 (Δγ_w = W − γ · 지금 모델 = 0) 을 코드에 넣고 γ 를 **같은 틀 · 같은 금속 면**으로 다시 내야 한다 (MP γ = PBE · 우리 W = PBE+D3 섞지 않음). 민감도: γ · W 시험 없음 · l_w 0.5 → 0.7 µm 에 반공극 −13 % (> GB 전도도 ≤ 10 %) · 우리 차수 어림 (모세관 / 전류 구동 Δμ @ 0.5 mA cm⁻²) 공극 규모 ≈0.4 % · 가장자리 ≈5–20 % → W 는 전체 성장 속도보다 가장자리 기하에 들어간다. 이 γ 는 W_ad 쪽 양이지 G_c 가 아니다 (I 축 규약 그대로) · 값 비교 행 없음.


### I-23. `lepley2015_modeling_interfaces_between_solids_li_battery_materials` — ★★★ (DFT · 방법 원전 · ⛔ W 값 없음) **계면 에너지의 변형 외삽 (정합 극한 = 하한) · 'Lepley 의 W' 는 남이 Dupré 로 만든 것**

- **무엇**: 주기 셀 계면 에너지 γ̃ 를 변형된 쪽 양 n_b 로 직선 외삽 → 절편 γ̃^lim (변형 뺀 계면 에너지 · 참값의 하한) · 기울기 σ (변형). Li \| Li₂S 네 배치 47 · 11 · 19 · 19 meV/Å² · Li \| Li₂O 30 · 26 · Li \| Li₃PO₄ 39 · 33 · 31 · Li₃PS₄ \| Li₂S 16 · Li₃PS₄ \| Li −216 (반응) (LDA · 1 meV/Å² = 16.02 mJ/m²).
- **점착 트랙에 주는 것 셋**: ① W_ad 보고서 8 절에 Li \| Li₂S 문헌값을 넣는다면 이 편은 '계면 에너지 (변형 외삽 · LDA)' 로만 — W 칸에는 W 를 직접 계산한 `wang2022_…` (이완 W · 식 4) · `seymour2021_…` (이완 W) 를 그 정의와 함께 ② Young–Dupré 를 쓸 때 기준 표면이 W 를 지배할 수 있다 — 같은 계면 에너지 (19) 인데 Li₂S (110) 대 극성 (100) 기준이면 ✎ W 차 ≈ 1.94 J/m² ③ 배치 · registry 집계 규칙과 '변형 지표' 를 결과 전에 정한다 — 최저 γ̃^lim 이 가장 억지스러운 배치였다.
- **DEM 쪽 쓰임**: 값을 넘기지 않는다 (LDA · W 아님). 방법만 — 우리 W_sep 에 '변형 몫' · 두께 연속 점검을 더할 근거.
- **금지**: 'Lepley W' 인용 · γ̃^lim 을 W 와 같은 줄 · −216 을 계면 에너지 크기로 · `yang2021_atomistic_…` `Table S1` 의 [3] 다섯 행을 '계산 W' 로.

### I-24. `baer2026_li_metal_argyrodite_interface_stability_transport` — ★★ (DFT · MLIP · ⛔ W 아님) **Li \| Li₆PS₅Cl 은 닿는 순간 반응한다 — 젖음 · 공극 판정의 상대는 SEI (antifluorite Li₂X)** · 반응 부피 수축 ✎ −21 %

- **무엇**: 종결 셋 모두 0 K DFT 이완에서 노출 P 가 환원되고 (γ_inter < 0), MLMD 에서 전해질 판 전체가 antifluorite Li₂S₀.₇₂P₀.₁₄Cl₀.₁₄ 로 바뀐다. 결정 SEI 를 지나는 Li 통과는 1 ns 에 0–8 번.
- **점착 트랙에 주는 것 셋**: ① W_ad 보고서 7 절의 Li \| 재료 W 에 Li \| LPSCl 을 넣는다면 **"반응 전 고정 기하" 인지 "반응 뒤 산물 계면" 인지 상태를 선언**해야 W 가 정의된다 — 실제 접촉은 곧 Li \| SEI 다 ② 문헌 Li \| Li₂S W (`wang2022_…` · `seymour2021_…` · 소환값) 는 2γ_Li 문턱 아래라 "SEI 가 생긴 Li \| LPSCl 은 소Li 쪽" 서술이 가능 — 순서만 ③ 이 논문의 종결 순위는 우리 두 종결의 면적비 근거가 아니다.
- **DEM 쪽 쓰임**: 반응 부피 수축 — ✎ Li₆PS₅Cl + 8 Li → Li₃P + 5 Li₂S + LiCl 은 반응물 부피의 약 −21 % (저장소 PBE 이완 LPSCl 248.2 Å³ f.u.⁻¹ + bcc Li 20.34 Å³ × 8 → `wang2022_resistive_…` digest 의 PBE 산물 부피 합 325.3 Å³) · MLMD c 길이 −14 ~ −21 % (면적 불변 가정 ✎ f.u. 당 −91 ~ −112 Å³). '계면 반응 = 국부 수축 → 접촉 감소' 시나리오 입력 후보 (속도는 이 논문에서 안 가져온다).
- **금지**: γ_inter · γ_surf 를 우리 W · γ 와 같은 줄 · `Table 5` 시간을 SEI 성장 속도로 · "결정 SEI 가 Li 를 막는다" 를 셀 저항 근거로.

### I-25. `kasemchainan2019_critical_stripping_current_dendrite_on_plating` — ★★ (인접 축 · 점착 정량 없음 · LPSCl) **Li\|Li₆PS₅Cl 박리 임계 전류 (CCS) 의 원전 — 박리 공극 → 다음 도금 덴드라이트 · 압력이 CCS 를 올린다** — ⚠ 접촉 면적 · 공극 분율 · 압력 이력이 숫자로 없어서 DEM 과 같은 눈금에 못 놓는다

> **무엇을 주나.** Li \| Li₆PS₅Cl \| Li 3 전극 (*Nat. Mater.*, 18, 1105 (2019)) · ⌀2 mm × 40 µm Li · ⌀5 mm 소결 펠릿 · 스프링 클램프 0.5 / 3 / 7 MPa · 반주기 1 mAh cm⁻². 3 MPa 안전 0.2 · 실패 1.0 / 7 MPa 안전 1.0 · 실패 2.0 mA cm⁻² · CCP 2.0–3.0 (두 압력 같음) · 0.5 MPa (< 항복 0.81) 는 셀 형성부터 어렵고 빨리 실패. 기전 도식 (`Fig. 4`): 박리 공극 → 삼중점 옆 Li 막이 공극을 가둠 → 다음 박리에서 다시 드러나 커짐 → 국부 전류 ↑ → 도금 덴드라이트.
>
> **★ DEM · 연속체 쪽에 닿는 곳.**
> ① **같은 눈금에 못 놓는 이유 여섯**: 접촉 면적 · 공극 분율 정량 0 (SEM 한 장 · XCT 2D 셋) · 압력은 조립 때 명목값 (운전 중 기록 없음 · 기준 면적 Li ⌀2 mm 대 SE ⌀5 mm 미기재 = 6.25 배) · 공극이 SE 입자 사이가 아니라 Li 금속 안 평면 계면이고 메우는 것이 시간 의존 Li 유동 (DEM 접촉 법칙에 없음) · 벌크 크리프 법칙에 명목 압력을 넣으면 ε̇ 10–10³ s⁻¹ 로 터짐 (유효 응력 ≠ 적층압) · SE 펠릿 밀도 · 거칠기 · 두께 미기재 · 휴지 · 온도 미기재.
> ② **쓸 수 있는 변환 (✎ · 대조 표적)**: CCS 괄호 → Li 공급 속도 괄호 3 MPa 0.27–1.35 · 7 MPa 1.35–2.69 nm s⁻¹ (v = jV_m/F) · 국부 전류 = 전체 전류 / 접촉 분율 (논문 p.1110 · 막힘층 없음 가정) · 겉보기 압력 지수 0.8–1.9 — 모형이 n 6.56 + 명목 압력으로 이 의존을 못 맞춰도 모형 실패로 읽지 않는다 (I-15 wang2019 와 같은 결론).
> ③ **압력 창**: 0.5 MPa 실패 · 3–7 MPa 에서 CCS 상승 · 25 MPa 이상은 Li 가 SE 기공으로 크리프해 단락 (`doux2020_stack_pressure_assb` · 펠릿 87 %) — 상한은 SE 기공률 (DEM 출력) 이 정한다 [우리 해석 · 두 논문 연결].
> ④ **점착**: 이 논문은 재지 않았고 결론에서 '표면 화학 · 미세구조 · 점착 · 기계 물성' 을 CCS 의 다음 변수로만 든다 (p.1110). W 와 잇는 쪽은 CCS (박리) 지 CCP (도금) 가 아니다.
>
> **⛔ 인용 금지 / 한정어**
> · CCS 를 숫자 하나로 인용 금지 — 압력 + '안전 값 / 실패 값' 을 같이.
> · 조건당 셀 1 · 오차 없음 · 판정 기준 정성 · 운전 온도 미기재 · 'creep 지배' 는 저자 해석.
> · LPSCl 값 — LLZO (I-14 · I-15 · I-17 · I-18) · Na (이 논문 `Fig. S7`) 와 섞지 않는다.
> · 우리 W 와 같은 줄 금지 (이 논문에 W 가 없다).
> 상세: digest §3b · §3h · §7c · §7d · §10.

### I-26. `sandoval2025_operando_xray_tomography_li_growth_stripping_anode_free` — ★★ (exp · operando μCT) **LPSCl 무음극 Li 석출 · 박리 3D — DEM 의 해상 기공 · 벽 효과 · 두께 비균일 · '연결 기공 ≠ Li 길' 대조 표적 (보정 아님)** · ⚠ 펠릿 밀도 · 기공률 · SE 두께 없음

> **무엇을 주나.** Li \| Li₆PS₅Cl \| (Au · Ag 100 nm)/Cu 반쪽 셀 셋 (지름 2 mm · 225 MPa 압착 · ≈ 10 MPa · 복셀 1.4–1.8 µm · 15 분). 굵은 분말 (< 100 µm) 셀 A: 집전체 쪽 부분 부피 (1116 × 368 × 364 µm) 의 해상 기공 0.55 % · 0.5 mA cm⁻² 2 mAh cm⁻² 동안 새 균열 = 같은 발자국 Li 의 49 % (✎ 새 균열의 82 % 가 집전체 쪽 364 µm 안) · 박리 뒤 ≈ 20 % 잔류. 고운 분말 (1–5 µm) 셀 B · C: 평평한 막 · 고전류에서 가장자리 필라멘트 · B 두께 sd 2.1–2.6 → 3.3 µm (CV 17 → 15 % ✎).
>
> **★ DEM 대조 표적 (digest §9-3 T1–T10 · 방향 · 차수만).**
> ① **해상 기공 분율** — DEM 침대에서 ≳ 2 복셀 (≈ 3.6 µm) 보다 큰 기공만 센 분율을 같은 크기 상자로 낸다 (0.55 % 는 펠릿 기공률이 아니다 · 작은 불변 기공은 필터로 지운 값).
> ② **'연결 기공 = Li 길' 을 쓰지 않는다** — 굵은 분말에서 새 균열은 원래 기공 옆에서 나며 기공을 닫았다 (`Fig. 2d,e`) · 접촉 응력 · 큰 입자 내부 파괴 쪽을 본다.
> ③ **벽 효과 두께** — 고운 분말 셀의 고장은 늘 가장자리 (B 렌즈 균열 벽에서 figure-read ≈ 0.15–0.3 mm · 첫 0.5 mA cm⁻² 증착부터). 다이 벽 근처 기공률 · 접촉 수 반경 분포를 같이 내고 '입자 지름 몇 개' 와 차수를 견준다.
> ④ **두께 CV** — 계면 접촉 분포 → 국부 전류 → 막 두께 CV 의 방향 (절대 sd 를 거칠기로 읽지 않는다).
> ⑤ **같은 전류 · 다른 분극** — A ≈ 890 대 B · C ≈ 170–200 Ω cm² (✎ \|V\|/j) · SE 두께로 나눠도 A/B ≈ 3 · A/C ≈ 4 ✎ — 분말 출처가 함께 바뀌어 교란.
>
> **⛔ 인용 금지 / 한정어**
> · 셀 하나씩 · 펠릿 밀도 · 기공률 · SE 두께 · 온도 없음 · 압력 변수 없음 → DEM 보정에 쓰지 않는다.
> · 원자료 sup2 'Case A' 시트는 작은 부분 부피 (≠ `Fig. 3c`) · B CE 92.9 % 는 원자료로 재현 안 됨.
> · `Fig. 1d,e` 로 층 두께를 재지 않는다 (세로 ≈ 1.4 배).
> · 우리 DEM 기준값 문서 (`litdb/our_dem_baseline.md`) 가 자리표시라 우리 숫자는 적지 않았다.

### I-27. `becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free` — ★★ (exp · ⛔ 점착 정량 없음 · ✅ LPSCl 계) **석출 Li 의 결정립 · 방위가 층 (Au · Ag · Bi) 과 박리 이력으로 바뀐다 — W_ad 7 절 Li 면 (110) 1 순위의 실험 근거 · Li 가 쌓이는 자리는 층 종류가 정한다**

> **무엇을 주나.** Ti | (Au · Ag · Bi 160 nm) | Li₆PS₅Cl | Li · 380 MPa 압착 · 15 MPa · 25 °C · 7.5 mAh cm⁻² @ 150 µA cm⁻² (cryo-BIB mm 단면 EBSD): 결정립 평균 폭 Ti 136 · Au 30 · Ag 30 · Bi 170 µm (Bi 는 811 µm 결정립 하나 — 빼면 ≈106) · IPF ∥ 계면 법선 Au <101> = Li(110) ∥ 계면 · Ag <111> · 박리 (10 − 5 mAh cm⁻² · 100 µA cm⁻²) 뒤 Ti 위 Li 는 거의 전부 <101> · 끝 상 Au → Li₁₅Au₄ 입자 · Ag → Li 에 녹음 (≈1 at%) · Bi → Li₃Bi 층이 LPSCl 쪽 · Li 는 Ti 쪽.
>
> **★ 우리 축에 닿는 곳.**
> ① **Li 면** — 실험에 실제로 나오는 면은 (110) (Au 도금 · Ti 박리 뒤) · (111) (Ag 도금) · (100) 은 우세하게 나온 적 없음 → W_ad 7 절: (110) 1 순위 · Ag 계 (111) 대조 · (100) 문헌 대조. 증착 Ag 는 (111) 조직 (`Fig. S14`) → 보고서 2-3 Ag(111) 선택의 실험 근거.
> ② **합금 구동력 ≠ 결과** — 적정 OCV 첫 평탄 Bi ≈0.84 ≫ Au ≈0.33 > Ag ≈0.25 V (figure-read) 인데 덮임 · 결정립 미세화는 Au ≈ Ag ≫ Bi → 7 절 ③ 에 'Li 속 M 용해 에너지' · 'Li 쪽 끝 화합물 (Li₁₅Au₄ · Li₃Bi)' 을 같이.
> ③ **Li 가 쌓이는 자리** — Au · Ag 박막: SE 쪽 (합금|LPSCl 사이) · Bi: CC 쪽 (Li₃Bi 를 지나) → I-21 (metzler2026 · Cu|C 사이) 과 다른 꼴 · W 계면 후보를 층 구조별로.
> ④ **Li 층 = 결정립 몇 개** (폭 30–170 µm ≥ 두께 44–64 µm) → I-16 (masias2019) 의 등방 다결정 Li 물성으로 넣을 때의 한계 문장.
>
> **⛔ 인용 금지 / 한정어**
> · 결정립 크기 · 방위 분율 · 평탄 전위를 계산 입력값으로 옮기지 않는다 (조건당 셀 하나 · IPF 세기 정규화 · MUD 없음).
> · 'Bi 가 결정립을 키운다' 로 인용하지 않는다 (결정립 하나에 기댄 평균 · 중앙값은 Ti 와 비슷).
> · 실험 방위를 'W 가 가장 큰 면' 의 근거로 쓰지 않는다 · registry (면내 방향) 는 실험에서 못 얻는다.
> · 박리 비교는 전류 (100 대 150 µA cm⁻²) · 도금량 (10 대 7.5) 이 같이 바뀌었다 · 공극 정량 없음 · 순수 금속 박막이라 Ag–C 복합층에 그대로 옮기지 않는다.
> 상세: digest §3d · §3e · §7c–§7g · §10 · §11.

### I-28. `haslam2025_alloying_interlayers_li_morphology_microstructure_anode_free` — (🏷 Jeff Sakamoto 공저 · 인접 축 · 점착 정량 0 · ⚠ LLZO) 합금 층 (Au · Ag) 무음극 Li — 형태 · 결정립 · 합금 상 행방 · CC|SE 접합이 옆 성장을 막는다 (추론)

> **무엇을 주나.** Ta-LLZO · 25 °C · 2.5 MPa · 6.1 mAh cm⁻²: 900 °C 확산 접합 맨 Cu 는 섬 모양 Li · ±17.5 µm · Cu 파손 · 0.25 mA cm⁻² 단락 / Au · Ag 100 nm + 얹기만 한 Cu 는 ±3.5 µm · 단락 없음 · Au 는 Li₁₅Au₄ 입자 (CC|Li 계면 줄) · Ag 는 녹음 · 결정립 40.8 ± 8.9 → 37.8 ± 26.0 · 33.6 ± 18.7 µm (분포 확대 · 계면과 나란한 경계).
> **★ DEM 쪽에 닿는 곳.** ① CC|SE 분리 기준 (접합 대 얹기) 이 도금 형태를 가른다 (정성 · 값 없음) · ② 석출 Li 다결정의 차수 (≈10–90 µm · 기둥형 대 섞임) · ③ 얇은 합금 층은 첫 도금 뒤 SE 에서 떠난다 → '인터레이어|SE 접촉' 은 핵생성 단계 입력이고 운전 중 계면은 Li(M)|SE.
> **⛔ 인용 금지 / 한정어.** LLZO 수치를 LPSCl 로 옮기지 않는다 · 조건당 n = 1 · 접합 유무 · 전류 교락 · '결정립 감소' 대신 '분포 확대' · 젖음 · 점착 측정이 아니다 · 대조 표적이지 보정 표적이 아니다.

### I-29. `chu2026_solubility_guided_interlayer_li_plating_stripping_garnet` — (인접 축 · ⚠ LLZO 계) 금속 인터레이어 친Li 성 화산형 — 박리 공극의 꼴 (Cu 국부 ≤ 25 µm · Ag 서브 µm 넓게 흩어짐) · 박리 반주기 중 분극 상승 · 0.520 MPa

> **무엇을 주나.** Ta-LLZO 대칭 셀 (0.520 MPa · 25 °C): CCD Cu 0.26 · Au 1.13 · Ag 0.65 · Pt 1.16 mA cm⁻² · Cu 박리 쪽 국부 공극 ≤ 25 µm (`Fig. S15`) · Ag 박리 쪽 두께 ≈0.3–0.6 µm 공극 띠가 계면 전체 (`Fig. 7c` · `Fig. S20` · figure-read) · Ag 정방향 반주기 중 전압 0.15 → 0.29 V · DC 278 → 525 → 288 Ω cm² (재도금에 회복) · 10 nm Au 는 거칠기 RMS 86 nm 를 못 덮어 CCD 0.35.
> **★ DEM 쪽에 닿는 곳.** ① 계면 공극 분포의 정성 표적 두 꼴 (크고 국부 대 작고 넓게) · ② 공극이 박리 중 자라고 재도금에 닫히는 가역 꼴 — 연속체 공극 모델의 검증 꼴 · ③ 얇은 코팅은 표면 거칠기보다 두꺼워야 한다 (기하 문턱) · ④ 압력 단계: 실험실 셀 아래쪽 끝 (0.52 MPa).
> **⛔ 인용 금지 / 한정어.** LLZO 수치를 LPSCl 로 옮기지 않는다 · 파괴 셀 단면 하나 · 공극 정량 없음 · 금속당 셀 2 개 · 흡수량 · N₀ 숫자 금지 (본문 §10).

### I-30. `lee2020_silver_carbon_composite_anode_all_solid_state_li_metal` — ★★★ Ag–C 층 원전: **Li 가 집전체 (SUS) \| Ag–C 사이에 쌓이고 Ag 는 Li 에 녹아 집전체 쪽으로 간다** — 위치는 탄소, 고르기는 Ag · 압력 세 단계 (제조 490 · 운전 2–4 · 무가압 0.1 C)

> **무엇을 주나.** Ag NP 60 nm : 카본블랙 35 nm (비정질) = 1 : 3 + PVDF · 5–10 µm on SUS 10 µm ‖ Li₆PS₅Cl 30 µm (아크릴 1 wt%) ‖ LZO 5 nm NMC90 6.8 mAh cm⁻² · 0.6 Ah 2 면 파우치 · WIP 490 MPa · 2 MPa · 60 °C (*Nat. Energy*, 5, 299 (2020)). 단면: 충전 = SUS / Li 25 µm (Ag 가 녹아 있음) / Ag–C / LPSCl · 방전 = SUS / Ag–C (Ag 가 아래쪽에 몰림) / LPSCl · 100 사이클 = 같은 자리 · Ag 작아짐. 대조: SUS 만 ≈19 사이클에 50 % (figure-read) · 탄소만 1 C/0.33 C 75 % (Ag 있으면 95–96 %) · 0.5 C 운전 불가 · Ag 만 0.33 C ≈72 mAh g⁻¹ (figure-read).
>
> **★ 우리 축에 닿는 곳.**
> ① **W 쌍 목록** — 운전 중 계면은 C \| SUS · Li(Ag ✎ ≈0.2–0.4 at%) \| SUS · Li \| 카본블랙 · LPSCl \| 카본블랙 (가장 오래 산다). LPSCl \| Ag(111) 는 첫 충전 전만. 집전체는 Cu 가 아니라 SUS (Cu 는 황화물과 반응 · `Fig. S4`).
> ② **I-20 (Metzler 2025) · I-21 (Metzler 2026) 과 같은 방향** — 이 논문이 원조 관찰이다. 탄소만 층도 같은 자리 (다공) 라서 '자리 = 탄소 · 치밀 = Ag' [카드 해석].
> ③ **DEM 압력** — 제조 490 MPa (등방 · 셀 두께 −5.5 %) · 운전 2–4 MPa (같은 성능) · > 4 MPa 단락 ↑ (자료 없음) · 0.1 C 무가압 — Li 항복 ≈0.8 MPa (`masias2019_…`) 보다 운전압이 높다.
>
> **⛔ 인용 금지 / 한정어**
> · W · 점착 · 핵생성 과전압 · 응력 수치 없음 — 맞출 표적이 아니다.
> · Ag vol% · 층 기공률 (✎ 질량으로 풀면 64–91 % · 세 숫자 불일치) · 탄소 탄성률 200 GPa (ref 45 · 다른 탄소) 를 DEM 입력으로 쓰지 않는다.
> · WIP 온도 · 유지 · 기공 = 원문에 없다.
> 상세: digest §3c · §3e · §3g · §3i · §6 · §7 · §10.

### I-31. `hiraoka2025_operando_raman_carbon_structure_anode_free_sulfide` — ★★ Ag/카본블랙 층의 CB 도 **운전 중 Raman 이 바뀐다 (리튬화 · 정성)** — Li 금속이 닿는 탄소는 맨 탄소가 아니다 · ⚠ LiC₆ 근거 아님

> **무엇을 주나.** CB (D50 38 nm) + Ag (60 nm) 1 : 3 + PVDF · 10 µm on SUS ‖ Li₆PS₅Cl ‖ LZO-NCM90 적층 셀 (WIP 490 MPa · 운전 ≈2 MPa · 318 K · *J. Mater. Chem. A* 13, 27960 (2025)).  단면 operando Raman (실온 · 0.11 mV s⁻¹): G 1583 → 1559 (충전 3.3–3.9 V) → 1575 cm⁻¹ (방전 끝) · ex situ 단면: Li 가 Ag/C | SUS 사이 (100 % 주석 ≈50 µm).
>
> **★ 우리 축에 닿는 곳.**
> ① **7-1 카본블랙 행** — 결함 · 작용기 면 + '충전 중 리튬화된 결함 탄소' 를 같이 볼 것 · Li\|C 의 W 는 맨 · 리튬화 두 끝 (범위).
> ② **8-3 문장** — 'Li\|C (리튬화된 탄소 · LiC₆)' → '흑연이면 LiC₆ · 카본블랙은 Li 양 미정'.
> ③ **집전체 SUS** — 7-1 Cu 행만으로는 이 계열을 못 덮는다 ([우리 그룹] kang2026 도 SUS).
> ④ **DEM** — 제조 490 MPa · 운전 ≈2 MPa · Ag/C 10 µm 대 Li 층 수십 µm · 구속 없는 단면으로 Li 가 새어 단락 (자유면 경계 주의).
>
> **⛔ 인용 금지 / 한정어**
> · Li 양 · 단계 (stage) · 상 동정 없음 — 'CB → LiC₆' 금지 · 탄소 몫은 ✎ 첫 충전의 수 %–10 % (대리 값).
> · 최대 변화는 단면 단락 (≈3.85 V) 뒤 스펙트럼 · 2 대역 맞춤 (셋째 띠 누락) · aspect ratio 는 비정규화 세기 지표.
> · `Fig. 4` 점 2 방전 ≠ `Table S2` · `Fig. 7` ≠ `Table S3` 평균 · operando 점 2 개 · ex situ 3/10 선택.
> 상세: digest §0 · §0-1 · §3-5 · §3-8 · §8 · §10.

### I-32. `choi2025_silver_exsolution_argyrodite_anode_free` — ★★ (exp + DFT · ⛔ W 아님) **SE 안 Ag⁺ 가 첫 충전에 씨앗이 된다 — W(LPSCl \| Ag) 는 '첫 충전 전' 계면 · 운전 중은 LPSCl \| SEI \| Li–Ag**

- **무엇**: Li₆₋ₓAgₓPS₅Cl 층의 Ag⁺ 가 첫 리튬화 1.8 V 에서 SE \| SUS 접점부터 입계 · 기공으로 석출되고, 더 낮은 전위에서 LiAg → Li₉Ag₄ → Li₁₀Ag₃ 로 합금하며, 도금 Li 속으로 퍼졌다가 박리 뒤 SE 입계에 합금으로 남는다.
- **점착 트랙에 주는 것 셋**: ① 우리 LPSCl \| Ag(111) W 의 **상태 선언** — 같은 논문 grand potential 로 보면 LPSCl 과 금속 Ag 가 함께 서는 전위는 ✎ ≈1.71–1.92 V 뿐이라, 이 W 는 '첫 충전 전 · 반응 전 · 금속 Ag' 의 값이다 (8-3 의 'LPSCl \| Ag 는 첫 충전 전의 계면' 을 전위로 뒷받침) ② 7 절 ③ 합금 구동력의 **실험 표적** — 상 순서 β (0.12) · γ₃ (0.04) · γ₂ (0.005 V) 와 DFT (MP) 단계 0.59 · 0.37 · 0.14 · 0.07 V · 순서 대조만 (상 이름이 다르다) ③ 8-3 과 **같은 방향의 관찰** — Ag 가 도금 Li 속에 퍼지고, 첫 석출은 집전체 접점에서.
- **DEM 쪽 쓰임** (출처 그대로 · 시나리오 입력 후보): 제조 압력 (반쪽 50 MPa 냉간 + 500 MPa 1 분 · 파우치 WIP 500 MPa · 80 °C) · 운전 적층압 (반쪽 20 MPa · 파우치 2.0 MPa) · 층 두께 (Ag-SE 10 µm (figure-read ≈12) · 캐스트 15 µm · 이중층 35 µm · LPSClBr 막 ≈700 µm) · 입도 1–3 µm · 도금 Li 5.0 mAh cm⁻² ≈ 23 µm (figure-read · ✎ 조밀 Li 24 µm) · '석출 Ag–Li 가 공극을 채운다' (`Fig. S18` · SEM 대비만 · 정량 아님).
- **금지**: 이 논문 숫자를 우리 W · ESW · 띠틈과 같은 줄 · 60 °C 95.0 % · 석출 뒤 σ 수치 · AIMD 를 Ag 확산 계수 · 장벽으로.

### I-33. `xie2024_agc_buffer_layer_lithiation_delithiation_mechanism` — ★★ (계산 · ⛔ W 아님 · ⛔ G_c 아님) **Ag/C 층 기전: 합금 구동력 (mV) · ASR 비대칭 · 점착 세기 (MPa) 비대칭 → CC 쪽 석출 · 압출** · ✎ 1 mV ↔ 7.4 MPa

- **무엇**: Ag–Li 는 실온에서 넓은 bcc 고용체 (x ≳ 0.47) 로 AgLi₂₅ 까지 Li 를 받는다 (계산). 연속체에서 BL/CC 의 ASR 이 작고 (입력) 점착이 약하면 (입력 · MPa) Li 가 CC 쪽에 쌓이고 BL/CC 가 먼저 벌어진다.
- **점착 트랙에 주는 것 셋**: ① W_ad 7 절 3 번 '합금 구동력' 을 `Fig. 5` 로 채운다 (새 계산 불필요) ② 7-1 Ag 행의 '충전 중 면' 을 정비 화합물 대신 B2-LiAg · D0₃-AgLi₃ · 희박 Li(Ag) 로 잡는 근거 ③ 8-3 의 C\|Cu 후보는 이 기전 전제 ('BL/SE 점착 > BL/CC + 적층압') 의 원자 수준 시험 — **순서만**.
- **DEM 쪽 쓰임**: ✎ 1 mV ↔ 7.44 MPa (V̄_Li 12.97 cm³ mol⁻¹) — 적층압 1 MPa ≈ 0.13 mV · 압력은 합금화 열역학보다 접촉 · 분리를 바꾼다 · 기공이 막히면 수 mV 구동력이 수십 MPa (2.6 mV → ≈19 MPa 상한) 를 만들 수 있다 (BL 내부 분리의 구동력).
- **금지**: 점착 세기 (MPa) 를 W · Γ 와 같은 줄 · 다공도 0.4 를 실측처럼 (kang2026 이 가져감) · 연속체 시간 · '방전 뒤 Ag 는 CC 위' 를 계산 결과로.

> 2026-11-24 추가 — `lee2020_silver_carbon_composite_anode_all_solid_state_li_metal` [Lee20AgC] — 0.6 Ah 2 면 파우치 **WIP 490 MPa** (온도 · 유지 · 매체 **미기재** · 장비 제품명 CIP 계열 · 진공 밀봉 파우치 · 대기 중) → 셀 두께 644.5 → 609.0 µm (−5.5 % · 3 · 7 일 무가압 이완 없음 · `Table S2`) · SE 막 ≈40 → 30 µm · Ag–C ≈9.6 → 7.9 µm (`Fig. S10b` 화소 잼) · **층 밀도 · 기공 숫자 0** (`Fig. S10` 정성 · 패널 c 눈금 없음) → '한 자릿수 기공' 의 근거로 쓰지 않는다 · 운전 2 MPa (2–4 같음 · > 4 단락 ↑ 서술만).

### I-34. `kotakadi2025_metallic_interlayers_li_li6ps5cl_operando_sem` — ★★ (exp · ⛔ 점착 정량 없음 · ✅ LPSCl 계) **증착 자리가 전기화학 접촉 면적을 바꾼다 (CPE Q 35 배) — DEM 접촉 분율의 대조 표적 · 층 부피 변화 (Bi +61 % 파괴 · In +52 % 멀쩡) · 0 MPa 에서 Li 가 쌓이는 자리**

> **무엇을 주나.** Li₆PS₅Cl 냉간 압착 (430 MPa) 위 Bi · In · Ag · Mg 100 nm: Bi 를 SE 위 대 SUS CC 위에 두면 CPE Q 163.9 대 4.637 µF s^(α−1) (35 배 · Brug ≈75 카드 산술 · 3 전극 · 셀 하나 · CC 압착 압력 미기재) · operando SEM (적층압 0 · 0.2 mA cm⁻²): Bi 는 LiBi → Li₃Bi (+61 %) 에서 박리 · 파괴 · Li 가 층 밑 기둥 · In (+52 % · 전체 +269 % · 증착 방울 막) · Ag · Mg (고용체) 멀쩡 · Li 는 층 위 방울 (1.5 mAh cm⁻² 입자 수 481 · 444 · 321) · 5 MPa 반쪽 셀: Bi 2 째 · 층 없음 3 째 사이클 단락 · CTTA: 전도 층이 SEI 를 키운다 (접촉 35 배 ↔ SEI 1.4 배 · figure-read).
>
> **★ DEM 쪽에 닿는 곳.**
> ① 접촉 분율 — '눌러 붙인 박 대 등각 막' 의 전기화학 접촉 비 1/35–1/75 (압력 미기재 → 같은 차수를 내나의 대조로만).
> ② 층의 부피 변화 · 연성이 접촉을 끊는다 (Bi) — 얼마나보다 어느 단계 · 무른 상이 받나 (In).
> ③ Li 가 쌓이는 자리는 압력 · 층 파괴에 따라 — 0 MPa (이 논문) 대 15 MPa (I-27 becker2026) 가 Bi · Ag 둘 다 반대.
> ④ SEI 는 접촉에 비례하지 않는다 (35 배 ↔ 1.4 배).
>
> **⛔ 인용 금지 / 한정어.** 0 MPa 형태를 가압 셀로 옮기지 않는다 · 'Q 35 배' 를 '면적 35 배' 로 단정하지 않는다 · CTTA 의 Mg 순위 (정규화 재현 안 됨) · 조건당 n = 1 · 점착 · 젖음 측정이 아니다 (점착 일은 저자 가설 · ref 24) · 대조 표적이지 보정 표적이 아니다.
> 상세: digest §3b · §3c · §3f · §7c · §10 · §11.

### I-35. `sandoval2023_alloy_interlayers_structural_electrochemical_evolution_anode_free` — ★★ (exp + 2D 전위 모형 · ⛔ 점착 정량 0 · ✅ LPSCl 계) **Au · Ag 100 nm 층이 LPSC 무음극의 박리 끝 접촉 손실을 줄인다 — Au 입자 약 절반이 SE 에 붙어 남는다 · Li 섬 전위 모형 = 덮임 분율 → 국부 η 의 식 (i₀ 미기재)**

> **무엇을 주나.** Li | Li₆PS₅Cl (375 MPa) | Cu 10 µm (± Au · Ag · Ni 100 nm) · 15 MPa · 25 °C · 0.25 mA cm⁻² · 1 mAh cm⁻²: 맨 Cu 는 불균일 석출 (≤ 3.4 µm · SE 기공 속 Li) · ≤ 5 사이클 단락 (8 셀) / Au · Ag 는 5.0–5.3 µm 고름 · 10 사이클 CE ≈99.1 % · Au → Li–Au 입자 Cu|Li · Li|LPSC 약 반씩 · Ag → 녹음 + Ag 풍부 입자 (Li|LPSC → 5 사이클 Cu|Li) · µCT 두께 지도 (2 mAh cm⁻² · Cu 0–40 µm 평균 6.7 · Ag 평균 10 µm) · in situ EIS 박리 끝 R_tot 상승 Cu +29.6 · Au +12.8 · Ag +5.3 Ω cm² (5 사이클 · 엑셀 산수) · 2D 모형 (κ 1.8 mS cm⁻¹ · 50 × 15 µm · BV) η 20 µm 0.03 · 5 µm 0.085 V.
>
> **★ DEM 쪽에 닿는 곳.**
> ① 박리 끝 국부 전류 = I/f (f = Li 덮임 분율) → η = (2RT/F)·asinh(I/(2 i₀ f)) — `Fig. 6C` 가 이 식 하나로 재현된다 (카드 산술 i₀ ≈0.5 mA cm⁻²) · SSE 수송 몫 < 1 mV → DEM 접촉 분율이 그대로 들어가는 자리 · 단 i₀ 를 먼저 정한다 (같은 논문 EIS 는 i₀ ≳5–26 mA cm⁻²).
> ② 접촉 손실의 상대 크기 (R_tot 상승 Cu ≫ Au > Ag) · 저주파 원호 10¹–10² Hz → 접촉 분율 → 임피던스 대조 표적 (kim2026 단일 주파수 법과 같은 대역).
> ③ 석출 두께 (FIB 5 µm 급 · µCT 0–40 µm 지도) → 석출 형태 대조 표적 (정성).
> ④ 압력 단계 펠릿 375 · 전극 붙이기 15 · 운전 15 MPa (µCT 225 · ≈10 MPa) — CC|SE 접촉은 15 MPa 로만 만들었다.
> ⑤ 합금 입자가 SE 쪽에 남는 배치 → 계면 접촉 모형에 '입자 덮임' 항 (W 순서 질문은 DFT 쪽).
>
> **⛔ 인용 금지 / 한정어**
> · 모형의 섬 크기 문턱을 수치로 옮기지 않는다 (i₀ 미기재 · 역산 i₀ 가 같은 논문 EIS 와 10–50 배 차 · 합금 = 비반응 경계).
> · 첫 CE ≈100 % 는 4 h 시간 상한 · 'Pristine' 라벨 의심 · '합금이 돌아온다' 는 박리 뒤 단면 없음.
> · 셀 하나씩 · µCT 셀은 지름 · 용량 · 전류 · 압착 · 적층압 · 분말이 실험실 셀과 다르다 · 젖음 · 점착 측정이 아니다 · 대조 표적이지 보정 표적이 아니다.
> 상세: digest §3e · §3f · §7c · §10 · §11.

### I-36. `park2025_li_kinetics_agc_porous_interlayer_reservoir_free` — ★★ (exp + 척도식 · ⛔ W 아님 · ⛔ G_c 아님) **Ag–C 층 안 Li 는 확산 크리프로 지나고, 그 속도 (∝ σ/r²) 가 환원 속도 (∝ I/φ) 를 못 따라가면 SE 쪽에 쌓인다** — 압력 · 전류 · Ag 입경으로 자리가 뒤집힘 · 처음 2D 기공 29 % (380 MPa 뒤)

> **무엇을 주나.** 카본블랙 Super C65 (50 nm) : Ag NP (200 / 50 nm) = 3 : 1 + PVDF 5 % · **7.2 ± 0.2 µm** on SS316 10 µm ‖ Li₃PS₄ (80 MPa 펠릿) · 층 \| SE **380 MPa** · **80 °C · 1 / 5 MPa** · 0.1–0.5 mA cm⁻² · 2 mAh cm⁻² (*Adv. Energy Mater.*, 15, 2405129 (2025)). 처음 2D 기공 29.1–29.2 % (cryo FIB-SEM 단면 한 장 · 380 MPa 뒤) → 1 mAh cm⁻² 뒤 4.4 / 8.2 / 3.1 %. 1 MPa · 0.5: 탄소만 균열 · **Ag 200 SE 쪽 (층 들림)** · Ag 50 집전체 쪽 덴드라이트 · 5 MPa 셋 다 집전체 쪽 · 전류 ↓ → 조밀.
>
> **★ 우리 축에 닿는 곳.**
> ① **W 순서 ≠ 자리** — 같은 층 · 같은 계면에서 압력 · 전류 · Ag 입경만으로 SE 쪽 ↔ 집전체 쪽이 뒤집혔다 → W 순서는 '느린 극한에서 어디가 열리나' 의 후보 (I-20 Metzler 2025 의 '핵생성 세기로 자리 예측 안 함' 과 같은 방향). 테이프 박리는 층 \| SUS 쪽이 약함 (정성 · I-33 Xie 의 점착 입력 순서와 같은 방향).
> ② **Li 흐름 법칙** — 1 µm Li 항복 95 MPa (298 K · ref 25) ≫ 적층압 1–5 MPa → 서브 µm 기공 안 Li 는 확산 크리프 (σ 선형 · r⁻²) 로 본다 · I-16 (`masias2019_…`) 의 벌크 멱법칙 크리프 (n 6.56) 를 층 안 기공에 그대로 쓰지 않는다 · 원자 입력은 W 가 아니라 Li \| C · Li \| Li–Ag 계면 확산 (δs Ds · ✎ `Fig. 3c` 로 역산 ≈2 × 10⁻²² m³ s⁻¹).
> ③ **DEM 기하 (시나리오 입력 후보)** — 층 7.2 µm (측정) · 2D 기공 29 % (측정 · 380 MPa) · Ag 50 / 200 · C 50 nm (공칭) · 3 : 1 질량 · ✎ Ag 5.2–5.9 vol% (고체) · ✎ Ag 입자 수 64 배 차 · 탄소만 층은 1 MPa 에서 수십 µm 조각으로 응집 파괴 → 균열이 Li 길 (I-26 '연결 기공 ≠ Li 길' 과 같은 방향).
>
> **⛔ 인용 금지 / 한정어**
> · 29 % 를 '흔한 Ag/C 층' · Lee 2020 층 · 3D 기공률로 쓰지 않는다 (✎ 부피 수지 긴장 — digest §10-⑦).
> · `Fig. 3e` θ = 1 을 판정선으로 · `Fig. 3a,b` 응력 (MPa) 을 입력으로 · GITT D 를 Coble Ds 로 쓰지 않는다.
> · SE = Li₃PS₄ · 80 °C — LPSCl 실온 값으로 옮기지 않는다.
> 상세: digest §3a · §3b · §6 · §7 · §10 · §12.

> 2026-11-25 추가 — `park2025_li_kinetics_agc_porous_interlayer_reservoir_free` [Park25AgC] — Ag–C 층 (카본블랙 : Ag 3 : 1 · PVDF 5 % · 캐스팅 · **7.2 ± 0.2 µm** · 시료 9 개) 을 Li₃PS₄ 에 **단축 380 MPa** 로 붙인 뒤 cryo FIB-SEM 단면 **2D 기공률 29.1 / 29.2 / 29.2 %** (단면 한 장 + 반복 한 장 · 분할 문턱 미기재 · 기공 최대 90 × 10⁻³ µm² ✎ 등면적 지름 0.34 µm) → Li 1 mAh cm⁻² 뒤 4.4 / 8.2 / 3.1 % · ✎ 처음 기공 부피 (2.1 µm) 가 층 안 Li 금속 0.5 mAh cm⁻² (2.4 µm) 보다 작아 29 % 를 3D 값으로 확정하지 않는다 · 같은 질문의 다른 2D 값 = `metzler2026_…` 26.7 → 18.5 % (500 MPa · ImageJ).

### I-37. `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes` — ★★★ (DFT · PBE · ⛔ G_c 아님) **원자 쌍정 입계의 분리 일 W_ad 와 결정 벽개 W_f — W_ad 요청문_03 트랙 B 의 '원자 입계 비교 기준'** · ⚠ I-33 `xie2024_agc_…` 과 **다른 논문** (같은 1저자 성 · 연도)

> 2026-12-06 추가 — `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes` [Xie24GB] (W. Xie · Z. Deng · Z. Liu · T. Famprikis · K. T. Butler · P. Canepa, Adv. Energy Mater. 14 (2024) 2304230 · DFT (VASP 6.3.0 · PBE · vdW 언급 없음) 표면 슬랩 + 180° 쌍정 (입계 법선 = 회전축 · 순수 twist) 입계 '590 모형' · 12-06 Claude API 묶음 10 번) — **Li₆PS₅Cl 화학량론 벽개 W_f = 2γ_min = 0.43 J m⁻² ((111) · SI `Table S4`) 는 I-6 Pustorino 의 0.37–0.47 안 · 쌍정 입계 W_ad = 2γ − σ 는 11 형식 0.11–1.02 J m⁻² (화학량론 셋 = 0.11 (111) · 0.28 (010) · 0.56 (110) · SI `Table S3`) — 11 중 6 형식이 W_f 보다 크다**
> · 원문 [인쇄 SI `Table S3` · `Table S4` · 본문 p.7–8]: σ (= γ_GB) 0.09–0.54 (화학량론 0.18–0.40) · γ 0.22–0.66 J m⁻² · K_Ic 입계 0.038 / bulk 0.105 MPa·m^½ — 이 K 는 DFT 가 아니라 문헌 E 22.1 GPa · ν 0.37 (PBEsol · Deng 2016 = `deng2016_elastic_superionic_electrolytes_dft` 와 같은 값) 에 입계 E −50 % (LLZO Σ5 한 편 [109] 의 이식) 를 얹은 산수다 · 입계 강도 (T_n,max) · 입계 강성 (K_n) 은 원문에 없다 · 이 편이 만든 입계 모형에 CSL Σ 값은 없다.
> · 우리 쪽: E 22.1 은 우리 comp1 E_VRH 22.06 GPa (PBE · relaxed-ion · `our_dft_baseline.md`) 와 0.2 % 차이지만 이 편이 계산한 값이 아니라 소환값이다 → '검증' · '일치' 로 쓰지 않는다 (같은 수치 사슬은 deng2016 카드 쪽 문장) · 우리 B₀ 26.23 에 대응하는 값은 원문에 없다 · DEM 결합 법칙에 바로 쓸 수 있는 것은 G_Ic 하나 (0 K · 가역 · 결맞는 쌍정 → 냉간 압착 접촉의 겉보기 면적당 W 는 더 낮을 수 있어 **상한 쪽**) · K_n · T_n,max 는 우리 사상 식 (E · ν · 목 반지름 a) 몫.
> · 이웃과의 자리: I-3 song2025 펠릿 G_c 6.15 (평면응력) · 5.31 (평면변형) J m⁻² = 이 편 W_f 의 14.3 · 12.3 배 · W_ad 최소의 56 · 48 배 [우리 산술] → 같은 줄 금지 (소성 · 거칠기 · 다결정 경로 소산) · `kim2024_mtp_argyrodite_disorder_gb` (§4.5 · MTP optB88-vdW · Σ3/Σ5 tilt · twist 6 형식) γ_GB ≈ 1.35–3.1 J m⁻² (그림 판독) 는 정의가 같은 꼴 ((E − nE_bulk)/(2A)) 인데 이 편 σ 의 2.5–34 배 [우리 산술] — 두 모형 집합을 한 W = 2γ − γ_GB 계산에 섞으면 W < 0 이 된다 (W 산출에 kim 값 금지).
> · ⛔ 'Li₆PS₅Cl 입계 W_ad = 0.11' 단독 인용 금지 ('11 형식 중 최소 = 화학량론 (111)' 을 함께) · K_Ic 0.038 을 'DFT 파괴 인성' 으로 쓰지 않는다 (문헌 E + E/2 가정) · 본문 p.4 의 {111̄} σ ≈0.23 / ≈0.57 (같은 S-rich 입계 · 두 환경) 은 SI `Table S3` 와 어긋난다 (표 = S rich 0.33 · S poor 0.21 = 서로 다른 두 모형) → 숫자는 표에서 · `Fig. 5` 의 Li₂S · Na₂S 입계 막대는 E 를 반으로 줄이지 않은 값으로 재현된다 (카드 §14 ①) · 무질서 (S/Cl · Li) 배열 처리는 원문에 없다.

### I-38. 🔨 취성 파괴 · 벽개 · 입계 분리 묶음 (2026-12-07 · 14 편 · Claude API) — **DEM 결합 법칙 입력의 부류 지도**

> 번호: 12-07 DEM 회신문 · 기록에서 '§I-37' 로 부른 절이 이것이다 — 복귀 머지 때 friendly 의 I-37 (Xie 2024 카드 · 12-06) 과 겹쳐 I-38 로 옮겼다.

> 왜: DEM 요청문 03 (LPSCl 1 µm 입계 물성 · `kb/projects/dem_request03_lpscl_gb_2026_12_07.md`) 과 DEM 트랙 B 의 약입계 민감도 — 입계 W_sep · 분리 곡선 T(δ) · K_IC 를 어디서 가져오는지 부류별로 묶는다.
> ⛔ 이 표의 부류끼리 숫자를 같은 줄에 두지 않는다 · 문헌 값은 소환값 (조건과 같이) · 우리 값은 위치만.

| 부류 | digest | DEM 에 주는 것 | 조건 · 주의 |
|---|---|---|---|
| 【DFT-W_ad^GB · W_f】 | `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` (같은 논문 카드 하나 더 = I-37 `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes`) | LPSCl 쌍정형 입계 W_ad 0.11–0.56 J m⁻² (화학량론 7) · W_f 0.43 | PBE vdW 없음 · 0 K · 면마다 쌍정 하나 (θ 자료 없음) · 저장소 단위 eV Å⁻² |
| 【DFT-이상 강도 적분 G】 | `borgsmiller2022_lower_limit_fracture_toughness_ideal_strength` | T(δ) 정의 (응력–변위 면적 = G) · K_IC 하한 | G 가 셀 길이 규약에 비례 · LPSCl 계산 없음 |
| 【실측 · 국부 강도 · K_IC】 | `ning2023_dendrite_initiation_propagation_li_ssb` | LPSCl 입계 국부 강도 σc 91.1 MPa · 거시 K_IC 0.69 MPa m^½ | 소결 펠릿 · 미세 외팔보 · 밀도 · 입경 조건 같이 |
| 【실측 · E · H · K_IC】 | `perera2024_fracture_toughening_solid_electrolytes_thesis` | LPSCl E · H · 국소 파괴응력 · K_IC 0.669 (SPS 98–99 %) · 냉간 압축 84 % 는 K_IC 못 잼 | 학위논문 값 (MRS 초록 0.76 과 다름) |
| 【해석 · Griffith 침투】 | `porz2017_li_metal_penetration_inorganic_se` | 흠 크기 a ↔ 침투 과전압 문턱 | 흠 크기 대부분 가정 |
| 【경험식 K_IC】 | `niu2019_fracture_toughness_model_solids` · `mazhnik2019_hardness_fracture_toughness_model` | 탄성 (G · B · E · ν · V0) → K_IC 어림 | Li 화합물 없음 · 부류 선택 의존 |
| 【MLIP · MD 균열】 | `yuan2026_llzo_phase_instability_fracture_mlff` · `lin2025_diboride_mlip_fracture_orientation_mode` · `sorensen2025_li_thiosilicate_glass_fracture_conductivity` | 균열 MD 절차 (셀 · 하중 · 외삽) | LLZO · 이붕화물 · 고전 힘장 — 값 이식 금지 |
| 【MLIP 정확도】 | `mehdizadeh2025_umlip_cleavage_energy_benchmark` · `focassio2024_umlip_surfaces_assessment` | UMA 로 입계 W 를 훑어도 되나의 근거 | uma-m-1p1 · 단일점 · 금속 · 단원소 표면만 — LPSCl 은 분포 밖 |
| 【DFT 2γ · 전자】 · 【phase-field】 | `tian2019_se_electronic_mechanical_descriptors_dendrite` · `pei2026_crack_dendrite_coevolution_phase_field` | 결함면 전자 · 균열–Li 결합 개념 · 열 기울기 효과 | 'fracture energy' = 2γ · 재료 상수 본문 없음 |

> 2026-12-27 추가 — `duan2023_operando_sem_lpscl_cracking_li_filament_al2o3_fiber` [Duan23SEM] (J. Duan · T. Fuchs · … · A. Henss · J. Janek, *Mater. Today* 70, 33–43 (2023) · DOI 10.1016/j.mattod.2023.10.003 · operando · in situ SEM + 사후 FIB 단면 · 계산 0) — **Li₆PS₅Cl 분리막의 균열은 Li 를 도금할 때 자란다.  시작을 직접 본 자리는 전류를 몰아 넣은 바늘 둘레와 Li 계면이고, "보이드에서 시작" 은 단락 뒤 단면 하나의 정황이다.**
> · 자리마다 시험과 압력이 다르다: 바늘 (적층압 없음 · in situ · 전류 밀도 12–1570 A/cm² 로 셀의 만 배 이상 · Au 층 넓이로만 흐른다고 볼 때 [판독 + 카드 산술] · 바늘만 댄 대조 없음) · Li 계면 (1 MPa · operando · 셀 하나) · 보이드 곁 (5 MPa · 단락 뒤 FIB 단면 하나 · 짧은 균열 하나가 보이드 옆 계면에 닿음 [판독] · 순서는 못 봄) · 표면 흠 (75 MPa · 임피던스만 재다 단락한 셀을 뜯은 사진 · 추론).  가장 길게 자란 균열은 Li 계면에서 펠릿 두께의 1/6–1/5 (≈200–360 µm) 아래에 있다 [판독 · 그림마다 눈금자가 어긋나 범위로 적음 · 시작점은 모름].
> · 균열 길이 (첫 도금 끝 = 100 으로 봄 · 셀 하나 · 오차 없음) [판독 Fig. 2]: 도금 0 → 100 · 박리 → 75 · 둘째 도금 → 181 % (마지막 세 점은 단락 뒤).
> · Al₂O₃ 섬유 5 wt%: 단락한 계단의 전류 (CCD) 1.5 → 4.0 mA/cm² (조건마다 곡선 하나 · 셀 수와 적층압은 원문에 적혀 있지 않음 · 섬유 셀의 전압 ÷ 전류가 4.0 앞에서 이미 따로 잰 펠릿 저항보다 낮음 — 두 시험의 펠릿 두께나 압력이 달랐을 수도, Li 가 일부 먼저 들어갔을 수도 있어 가르지 못함 [판독 · 카드 해석]).  **파괴 인성은 재지 않았다** — "과전압 2.5 배" 는 전류가 2.7 배인 것으로 거의 설명된다 [카드 산술].  본문의 K_IC 0.23 MPa·m^½ 는 Li₂S–P₂S₅ 유리의 인용값이다.
> · 우리 쪽 [하중이 달라 판정 안 함: 저쪽은 다 만든 분리막에 Li 를 도금할 때, 우리는 300 MPa 로 누르고 뺄 때]: 견줄 자리는 **뺀 뒤 SE 표면에 남은 구멍** 하나다.  이 논문의 바늘 시험용 펠릿 (일축 380 MPa · 3 분 → 등방 200 MPa · 10 분) 표면에는 길이 2–4 µm 의 구멍과 ≈4–6 µm 의 가는 틈이 남아 있고 [판독 Fig. S12 · 깊이는 모름], 우리 순수 SE 의 300 MPa 기공 10–13 % (진밀도 1.64 g/cm³) 는 부피 평균이라 표면 흠의 크기를 말해 주지 않는다 → 단계 6 (압력을 빼는 계산) 에서 벽 쪽 면의 구멍 길이 · 깊이를 따로 낸다.
> · 흠 크기의 기준값은 원문에 **없다** (식 σ_p ≥ K_Ic/(y√(πa)) 의 꼴만 · σ_p = 도금이 만드는 응력 · K_Ic = 파괴 인성 · y = 모양 계수 · a = 흠 길이).  `song2025_porous_…` 의 냉간 압축 LPSCl K_IC 0.17 MPa·m^½ (기공 13 %) 을 넣으면 계면 과전압 10 mV (74 MPa) · y = 1.12 (`porz2017_…` 의 표면 균열 값) 에서 a ≈1.3 µm [카드 산술 · 자릿수만 · 날카로운 균열의 식이라 둥근 구멍에 그대로 쓰면 위험을 크게 잡음].
> · ⛔ "보이드가 균열을 일으키는 것을 operando 로 봤다" · "섬유가 인성을 올렸다" 로 옮기지 않는다 · ⛔ 기공 · 밀도 · 입경 [미확인].  DEM 한계 · 소성 · 제조압을 뺄 때: 말 없음.

### I-39. `hong2026_anode_free_ssb_interfacial_engineering_review` — ★★ (리뷰 · 자체 데이터 0 · W 아님 · G_c 아님) **무음극 SSB 계면 공학 지도 — 부피 1 mAh cm⁻² ≈ 4.85 µm · 압력은 '창' (낮으면 공극 · 높으면 SE 균열 · 하드웨어 질량) · Table 2 압력 1–30 MPa · RT–80 °C**

> **무엇을 주나.** *Chem. Eng. J.*, 545, 179721 (2026) · SE 네 부류 비교 (`Table 1` · `Fig. 4`) → 실패 기전 (`Fig. 5` · 박리 공극 · 적층압 창) → 탄소 층 · Ag–C · 전환 · 이중층 · SE 쪽 Ag exsolution (`Fig. 6` · `7`) → 분석법 (`Fig. 8`–`10`) · `Table 2` AFSSB 16 편 셀 조건.
>
> **우리 축에 닿는 곳.**
> ① **부피 변화 입력** — 조밀 Li 1 mAh cm⁻² ≈ 4.85 µm (산술 4.851 · Li 0.534 g cm⁻³) · 3–5 mAh cm⁻² → 15–25 µm / 반주기 · 다공 석출이면 더 두껍다 · cryo-FIB 실측 1 mAh cm⁻² = 4.4 µm (ref 61 · Mg/W 층 · 조밀 대비 산술 90.7 %).
> ② **압력 창** — ref 22 (1 차 미확인) 2 → 10 MPa 에 최대 석출 1.24 → 4.56 mAh cm⁻² · 리뷰 결론 '높은 압력으로 덮지 말고 현실 · 고른 압력 창' · `Table 2` 의 ≤ 2 MPa 행 = 50 (1 MPa · 80 °C) · 52 · 62 (2 MPa) · 17 (2–4 MPa · 60 °C).
> ③ **pressiometry** — `Fig. 10b` (ref 77 · 자기 인용) 1 mAh cm⁻² 까지 압력 변화 figure-read ≈ 0.013–0.069 MPa (AgC150 · 030 · 010) — 장치 · 셀 · 용량 의존이라 다른 논문 ΔP 와 크기 비교 금지 (ahn2026 원고 digest 의 operando ΔP 와 자릿수가 다르다 · 값은 그 카드에서).
> ④ **W_ad 카드 쌍 근거** — Li₂S · Li₃P · LiCl \| Li (`Fig. 8d` XPS · `Fig. 9e` ToF-SIMS 상별 불균일 SEI) · Ag(111) \| Li · Li₃Ag \| Li (`Fig. 6d` · `Fig. 8c` · LLZO 계 XRD).
>
> **인용 금지 / 한정어**
> · `Table 2` 칸을 DEM 입력으로 쓰지 않는다 (칸 오류 의심 다섯 · 별표 추정 · SE 종류 열 없음).
> · `Fig. 6f` 응력 지도 (+100 ~ −300 MPa) 는 원 논문 (ref 50 = I-36) 모델 출력 — 입력 금지 (I-36 규율과 같음).
> · 점착 · 핵생성 세기 수치 0 — W 순서 근거로 쓰지 않는다 · LLZO 결과 (`Fig. 8b,c` · `9d`) 를 LPSCl 로 옮기지 않는다.
> 상세: digest §3 · §4.4 · §7 · §10 · §15.

> 2026-12-08 추가 — `hong2026_anode_free_ssb_interfacial_engineering_review` [Hong26AFRev] — 무음극 SSB 리뷰 (자체 데이터 0) · 부피 환산 · 압력 창 · Table 2 조건 지도 · pressiometry 예 · 상세 위.

### I-40. `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` — ★ (Li 금속 음극 · 실험 + DFT · DEM 계산 0) **DEM 과 닿는 실험 조건 셋은 옮기지 않는다 — SE 100 MPa 30 s 압착 한 점 · AFM DMT (Li 위 막) · W_adh (γ 기준 · Li 음극 쪽)**

> **무엇을 주나.** *Small*, 0, e76829 (2026) · GaI₃ 적하로 Li–Ga 합금 + LiI 인공 SEI · Li \| Li₅.₅PS₄.₅Cl₁.₅ · 본체는 SE · DFT 축 (`comparison_vs_ours.md` §J-113).
>
> **DEM 축에 닿는 곳 (전부 '입력 아님').**
> ① **압착** — SE 120 mg · 100 MPa · 30 s (SI p.S3) · 기공률 · 밀도 · 두께 · 탈압 측정 없음 → 단계 4 대조값 아님 · 랩 표준 (순수 SE 10–13 % · 1.64 g cm⁻³) 과 견줄 숫자 없음 · 운전 압력 · 온도 [미확인].
> ② **DMT 탄성률** — 평균 맨 Li 3.23 · GaI₃@Li 14.29 GPa (p.3) · Li 위 얇은 막을 기판째 잰 값 · 색 막대 음의 값 (맞춤 인공물) → 우리 E_eff · MPM E (SE 입자) 와 다른 물질 · 다른 측정 → 입력 금지.
> ③ **W_adh** — 0.26–1.45 J m⁻² (Li 음극 쪽 SEI 상 \| Li · W = γ_A + γ_B − σ · γ 값 없음) → 우리 결합 법칙의 양극 쪽 W 갈래와 계면 · 정의가 다르다 · 부류 = DFT 점착 일 (G_c 아님).
> 상세: digest §0-1 · §7-2 · §10.

> 2026-12-18 추가 — `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` [Pang26GaI] — Li–Ga/LiI 인공 SEI · DEM 입력 아님 (위 세 줄) · 상세 위.

### I-41. `song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb` — ★ (음극 쪽 중간층 · 실험 · DEM 계산 0) **MXene–Si–Ag 2–4 µm 중간층 — 옮길 값 0 · 조건 꼬리표 셋: 운전압 경로 (0.21 MPa 는 계산) · 용량당 스택압 요동 ≈0.31 MPa/(mAh cm⁻²) [판독] · 척도마다 바뀌는 경도 순서**

> **무엇을 주나.** *Adv. Energy Mater.* 16, e71461 (2026) · POSTECH (외부) · Ti₃C₂Tₓ + 다척도 Si + Ag 중간층을 LPSCl 과 In–Li/Li 사이에 · NCM811 전셀 40 MPa 500 회 84.5 % · 코인셀 ≈0.21 MPa 200 회 72.4 % · 파우치 5 MPa.  DFT 0 → `comparison_vs_ours.md` 행 없음.
>
> **DEM 축에 닿는 곳 (전부 '입력 아님').**
> ① **압력 이력** — SE 149 MPa 1 분 → 양극 + SE + 중간층 497 MPa 5 s → 전체 497 MPa 1 분 → 운전 40 (지그) · ≈0.21 (코인 스프링 선형식 **계산** · SI 다른 쪽 0.23) · 5 (파우치) · 63.5 MPa (하중 셀 실측 평균) [SI p.4–10 · p.8] — 탈압 경로 · 되돌아온 두께 없음 → 단계 6 문헌 표에 '경로' 칸 (측정 / 계산 / 보정) 의 근거.
> ② **스택압 요동** — 63.5 MPa 위 사이클당 1.43 (중간층) vs 0.43 MPa (참조) [p.8] · 용량당 ≈0.31 vs ≈0.15–0.21 MPa/(mAh cm⁻²) [판독 그림 5d] — I-10 (`kang2026_stress_regulated_…`) 의 ΔP/Q ≈0.5 와 같은 꼴의 둘째 점 · 틀 순응 · In–Li · 중간층 Si 몫이 섞인 합 (재료 물성 아님).
> ③ **역학값** — 전극 압입 경도 3.5–12.2 MPa [판독] · 탄성률 142–259 MPa · 입자 파괴 57–150 MPa · AM–FM 국소 GPa (순서 반대) · SAICAS 힘 (N · 날 폭 · 깊이 없음 → G_c 환산 불가 · W 아님) — 우리 E_eff 1.35 GPa · P_y 138 MPa · MPM E 1.53 · σ_y 0.30 GPa 와 다른 양 · 다른 재료 → 입력 금지.
> ⛔ 수은 기공 7.15 % · 1.21 g cc⁻¹ · 0.79 mg cm⁻² · 2.5 µm 는 서로 모순 (골격 1.30 g cm⁻³ < Si 2.33 [카드 산술]) → 랩 표준 (순수 SE 10–13 % · 1.64 g cm⁻³) 옆 같은 표 금지.
> 상세: digest §0-1 · §3-1 · §3-3 · §3-6 · §3-8 · §7-2 · §10.

> 2026-12-21 추가 — `song2026_mxene_si_ag_dual_seed_interlayer_chemomech_low_stack_pressure_sulfide_assb` [SongMXSiAg26] — 음극 쪽 MXene–Si–Ag 중간층 · DEM 입력 아님 (위 세 줄) · 상세 위.

---

### I-42. `palmer2026_soft_oxyhalide_garnet_hetero_electrolyte_contact_low_pressure_reservoir_free` — ★★ (exp + 2D 상장 모델 · ⛔ W 아님 · ⛔ G_c 아님 · ⚠ 가넷 LLZTO 계) **무른 옥시할라이드일수록 가넷 면에 넓게 붙어 이종 전해질 계면 R 이 낮다 (1.8 MPa 150–270 Ω cm² · 모델 접촉 분율 55 MPa 17 / 28 / 47 %) · LLZTO 위 탈젖음 Ag 씨앗 무저장 전셀 1–7 MPa**

> 2026-12-21 추가 — `palmer2026_soft_oxyhalide_garnet_hetero_electrolyte_contact_low_pressure_reservoir_free` [Pal26EES] (Palmer · Singh … Janek · Sakamoto · Nazar, *Energy Environ. Sci.* 19, 3283–3299 (2026) · 🏷 Jeff Sakamoto) — **계면 둘: SE \| SE (옥시할라이드 \| 가넷 · 이 논문의 주제) 와 Li \| 가넷 \| Ag 씨앗 (무저장 음극)**
> · 원문 [인쇄 p.5–8 · 표 S2 · 판독 그림 4e]: H-E 계면 R (55 MPa · 25 °C) LNOC 150 ± 24 · LTOC 155 ± 10 · LAOC 35 ± 5 Ω cm² · C 3.6 · 2 · 7 µF cm⁻² · 1.8 → 8.5 MPa 에서 R ↓ (LNOC 249 → 89 · LAOC 150 → 56) · C ↑ (LAOC 4.4 → 10.9 µF cm⁻²) — 저자: 기하 전류 협착 · *"mechanical properties have a larger influence on the H-E resistance than the ionic conductivity"* · 문헌 LPSCl \| LLZO 9368 Ω cm² (1 MPa) · ≈175 (30 MPa) (다른 논문).
> · 원문 [인쇄 p.4–5 · 판독 그림 2c]: 2D 모델 — 평면 무른 전해질 \| Sq ≈220 nm LLZTO · 55 MPa 접촉 분율 LPSCl 17 · LNOC 28 · LAOC 47 % (0.05 계단) · σ_y = H/3 · 방법 · 매개변수 0.
> · 원문 [인쇄 p.10–13 · SI p.7 · p.22]: Ag 100 nm 스퍼터 → 400 °C 탈젖음 씨앗 (대부분 < 1 µm) · 합금 평탄부 100 · 44–50 · 11–12 mV (IR 보정) · 반전지 CE 99.66 (7) · 99.67 (5) · 99.42 (3) · ≈97.61 % (1 MPa) · 무저장 전셀 평균 99.57 % · 1 MPa 157.6 mAh g⁻¹ · 순환 뒤 Ag 가 LLZTO 에 다시 붙음 (면도날로만 긁힘 · 정성).
> · 우리 쪽: 단계 7 결과 전 대조 (접촉 분율 ↑ ⇒ 계면 C ↑ · R ↓ 방향 · 경도 ↓ ⇒ 같은 압력의 접촉 분율 ↑) · W_ad 보고서 §7 에는 '가넷 위 Ag 씨앗 · 1 MPa 까지 CE' 꼬리표 하나 (W 수치 0).
> · ⛔ 가넷 계 숫자를 LPSCl \| Ag–C 로 옮기지 않는다 · ⛔ 2D 접촉 분율을 우리 3D 접촉 분율과 같은 눈금에 두지 않는다 · ⛔ '면도날로만 긁힘' 을 점착 세기 · G_c 로 쓰지 않는다 · 초록 '<150 Ω cm² at 2–3 MPa' · '2–3 배' 는 LAOC 하나만 (카드 §10-1 · §10-3).

### I-43. `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` — (2D phase-field 사이클 모델 · ⛔ W 아님 · G_c 부류) **180° 박리로 잰 계면 G_c 셋 0.96 / 0.65 / 0.48 J m⁻² — 층 박리 값을 입자 계면 G_c 로 쓴 사례** (2026-12-21 · 듀엣 · N-211)

> 2026-12-21 추가 — [Kong27PF] (`kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` · 2D phase-field 입력 · ⛔ W 아님) — **180° 박리 (폭 25 mm · 10 mm/min · 반복 5) 로 잰 '계면' G_c 셋 = NMC/SE 0.96 · 분리막 0.65 · 집전체 0.48 J m⁻²** [인쇄 Table 2 · 부록 B · 식 (B.1) G = 2F/w] — **G_c 부류 (실용 박리 인성)** · 그림 B1(a) 로는 복합 양극 층 안 박리라 'NMC 입자 | SE 계면' 의 값이라는 근거가 약하다 [카드 해석] · 박리 힘 판독 평균 12.58 / 8.02 / 5.93 mN → 1.006 / 0.642 / 0.475 J m⁻² (인쇄와 ±5 %) [판독 그림 B1(b) · 카드 산술] · 산포 [미확인] · 같은 논문의 SE 몸체 G_c 6.15 는 song2025 (I-3) 다공 펠릿 값 (E 4.7 GPa 짝) 을 E 29 GPa 모델에 쓴 것. · 우리 쪽: 접촉 원장 G_c 입력 폭의 문헌 점 하나 (Bucci 2.8 ± 1.8 · Taghikhani 가정 1.0 옆) — 결과 전 대조용, 맞춤에 쓰지 않음 · ⛔ W_ad (DFT 분리일) 와 같은 표 금지 · ⛔ 층 박리 값을 입자 계면 값으로 부르지 않는다.

### I-44. `yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer` — ★★ (실험 + 2D 위상장 FEM + DFT NEB · ⛔ W 아님 · ⛔ G_c 아님 · DEM 계산 0) **Bi–C 나노 기공 중간층의 '석출 플럭스 ↔ Li Coble 크리프 플럭스' — 결과는 크리프 설명과 맞지만 크리프를 잰 자료가 없다** (2026-12-23 · 듀엣 · N-254)

> **무엇을 주나.** Bi 50 nm / 1 µm + 카본블랙 층 (나노 층은 Bi : C 4 : 6 · ≈2 µm · 마이크로 층의 비 · 두께는 원문에 안 적힘) · Li₆PS₅Cl · 만드는 압력 150 (SE) / 300 (층) / 200 (양극) MPa · 운전 5 MPa (대칭) / 15 MPa (전지) · 60 °C. CCD 8.1 / 4.5 / 1.3 mA/cm². 리튬화 뒤 층의 2D 기공 크기 분포 [판독 `Fig. S8` e]: 나노 합 ≈4.6 % (200 nm 위 0) · 마이크로 합 ≈7.2 % (500 nm 위 3.1).
>
> **★ 우리 축에 닿는 곳.**
> ① **Li 흐름 법칙을 크기로 가르는 생각** (저자가 모사에 층마다 넣은 가정 · 크리프를 잰 자료 없음) — 서브 µm 틈은 σ 에 비례 · d⁻³ (Coble), 벌크는 멱법칙. I-16 (`masias2019_…`) 의 멱법칙을 틈에, 이 식을 벌크에 그대로 쓰지 않는다. I-36 (`park2025_…`) 과 같은 틀이다.
> ② **플럭스 비 K = d ε̇ φ F V_m / I 는 자릿수 어림 도구** — 응력 = 적층압, φ = 1 로 가정하면 이 논문의 입력으로 0.21 (2 mA/cm²), I-36 카드의 되셈 확산 값과 Li 원자 부피 (2.16 × 10⁻²⁹ m³) 를 함께 넣으면 ≈35–42 다 (앞자리 상수 50) [카드 산술]. 확산 값 · 앞자리 상수 · φ 에 따라 판정이 뒤집히므로 문턱 1 을 판정선으로 쓰지 않는다.
> ③ **기전을 손으로 넣은 모사는 기전의 증거가 아니다** — 층마다 다른 크리프 법칙을 지정했고, 적지 않은 σ_ref 가 ≈37 MPa 아래면 (5 MPa · 50 nm) 전위 크리프가 Coble 보다 빨라진다 [카드 산술].
>
> **⛔ 인용 금지 / 한정어**
> · `Table S1` 의 D_gb 1 × 10⁻¹⁵ m²/s · n 4 · E · ν 를 물성값으로 옮기지 않는다 (출처 없음 · 측정 아님).
> · `Fig. S1` 의 응력 · `Fig. 1` 의 140 ↔ 380 s 를 입력이나 비교값으로 쓰지 않는다.
> · 8.1 mA/cm² 는 60 °C · 5 MPa 와 함께만 (25 °C 2.0). 음극 쪽 층이라 복합양극 기공과 견주지 않는다.
> 상세: 카드 §4b · §5 · §6a · §8 · §9 · §13a.

## J. tortuosity 정의 묶음 — **같은 양 · 다른 이름** (2026-10-03 신설 7 편 · 같은 날 10 편 + 10 편 추가 = 27 편)

> 문헌마다 같은 양을 τ 로도 τ² 로도 부른다. 이 절은 **양**으로 묶고 이름은 원문 그대로 병기한다.
> 우리 쪽 정의: 웹앱 τ_Lap,eff = √(φ_SE·σ₀/σ_full) (`webapp/app.py:2610` · σ_full = 전체 단면 정규화 `scripts/network_conductivity.py:857`).  φ_SE = **모든** SE 구 부피 합 ÷ 전극 부피 (비관통 SE 포함 · 겹침 이중계상 — `scripts/dem_analysis_core.py:1128–1129`).
> ★ **τ 명명 규약 비준 (2026-10-03 · 메인 리포 CLAUDE.md ★★ τ 블록)**: 키 `f_ion_<mode>` · `tau2_ion_<mode>` (옛 이름 T) · `tau_ion_<mode>` · `tau_geo_SE_dij`.  'tortuosity factor' 는 tau2 에만 쓴다.

| 양 (우리 기호) | 정의 | 문헌 이름 (원문) | 카드 |
|---|---|---|---|
| f | σ_eff/σ₀ | ε/τ² "diffusibility" (Tjaden) · f_e = ε/τ_F (COMSOL 5.6 Eq 6-6) · 1/N_M · 1/N_m (Park 2019 p.124: N_m = τ/ε = σ₀/σ_eff) · ε/τ (Thorat Eq 1 κ_eff = κε/τ · Kato Eq 2 κ_eff = (ε/τ)κ · Malifarge Eq 8 κ_eff = (ε₂/τ₂)κ) · 1/Z̃(0) (Cooper 개방계 Z̃(0) = τ/ε) · 1/F (Wiedenmann formation factor) · Asano f 0.125/0.078/0.055 (원문 값만으로 확정되는 유일한 양) | `tjaden2018_…` · `landesfeind2016_…` · `park2019_…` · `thorat2009_…` · `kato2018_…` · `malifarge2017_…` · `cooper2017_…` · `wiedenmann2013_…` · `asano2017_…` |
| **tau2** (옛 이름 T · 키 `tau2_ion_<mode>`) | φ·σ₀/σ_eff = φ/f | κ = τ² "tortuosity factor" (Tjaden · Bielefeld 2020 · Minnmann 2021 보고값) · τ (Landesfeind Eq 5 N_M = τ/ε · TauFactor `TauFactor.m:3495` · Nguyen Eq 1 · Park 2020 SI Fig S9 · COMSOL τ_F) · τ_exp = τ_elc 'electrical tortuosity' (Holzer Eq 2) · τ_FEM (Ender Eq 2) · 'tortuosity' τ (Froboese Eq 15) · τ_eff 'effective tortuosity' (Kaiser Eq 2 — 2021 같은 그룹은 τ²) · τ_cond · τ_diff (Hlushkou Eq 3 · Eq 9) · τ (Landesfeind 2018 Eq 9) · τ = ε·N_m (Park 2019) · j = (εσ/τ)∇φ 의 τ (Park 2020 CEJ SI Fig S2) · PI τ (Pouraghajan Eq 1–2) · Minnmann R_ion 의 원전 = Siroma 표 3 T형 open–open (DC → L·z_A, 관통) · τ "tortuosity" (Thorat Eq 1 — "factor" 낱말 0 회) · τ "tortuosity factor" (Kato · 기호는 τ 지만 이미 τ² — 제곱하지 않는다) · τ₂ "electrolyte / pore tortuosity" (Malifarge) · τ "tortuosity factor" Z̃(0) = τ/ε (Cooper = TauFactor 같은 양) · "electrode resistance tortuosity" (Morasch → Landesfeind 2016 Eq 13) · τ_elc "electric tortuosity" (Wiedenmann Eq 6) · Asano "tortuosity 4–6" (식 없음 · φσ₀/σ_eff 재구성만 자릿수가 맞음 · 기공 미보고라 상한) | 7 편 + 이번 10 편 · `thorat2009_…` · `kato2018_…` · `malifarge2017_…` · `cooper2017_…` · `morasch2018_…` · `wiedenmann2013_…` · `asano2017_…` |
| tau = √tau2 (키 `tau_ion_<mode>` · 웹앱 τ_Lap,eff) | √(φσ₀/σ_eff) | τ (Tjaden 식 3) · τ_i (Minnmann) · 'electron/ion transport tortuosity' τ_e · τ_ion (Hong 2026 Fig. 3i,j — 식 미기재 · ref 28 방법 · ✎ τ²·σ_eff 가 두 시료에서 같다 → √ 꼴) | `tjaden2018_…` · `minnmann2021_…` · `hong2026_high_valence_…` |
| τ_geo (키 `tau_geo_SE_dij`) | 최단 경로 / 두께 | τ = Δl/Δx (Tjaden 식 1) · τ_path (Landesfeind Eq 3) · τ_i = l_i/l₀ (Minnmann Eq 3) · τ_geom (Ender) · τ_geo = skeleton Dijkstra ÷ 입출구 거리 (Holzer) · τ_geo = skeleton Dijkstra l_eff/L · **모든** source–sink 쌍 평균 ÷ 두께 (Wiedenmann p.1452 — 원문은 이 기하 τ 를 'tortuosity factor' 로 부른다 = 우리 규칙과 **이름 반대**) · 같은 8 시료 평균 1.77 (원문) ↔ 1.62 (Holzer 카드) = 분모 · 쌍 규약 차 | 우리 τ_Dij · τ_Dij,all · 벽 τ · `ender2011_…` · `holzer2013_…` · `wiedenmann2013_…` |
| τ_e (우리에 없음) | R_ion·A·κ₀·ε/L (대칭셀 EIS-TLM · 이중층 경계) | electrode tortuosity factor (Nguyen Eq 2) · Landesfeind Eq 13 의 τ · Landesfeind 2018 EIS τ (차단 대칭셀) · Kaiser TLM τ · Pouraghajan BE τ (eSCM) · Siroma Z/E형 (z_C = 0) 저주파 L·z_A/3 (de Levie) · Malifarge τ₂ (차단 대칭셀 Z형 TLM 전 스펙트럼 · Eq 11 = Tröltzsch–Kanoun ≡ Siroma Z형 open–open ≡ Landesfeind 2018 Eq 1 ≡ Pouraghajan Eq 5) · Morasch 차단 겉보기 τ (방향 의존 — 투과형은 방향 무관, A3463) · ⚠ Cooper 는 τ_e 지배식의 원전이 아니다 (부피 축전 확산 · FD 틀 · DC 관문) | `nguyen2020_…` · `landesfeind2016_…` · `landesfeind2018_…` · `kaiser2018_…` · `pouraghajan2018_…` · `siroma2015_…` · `malifarge2017_…` · `morasch2018_…` · `cooper2017_…` |
| (우리 열 없음) | δ = τ_geo/τ_exp (τ_geo 1 승) · β = (r_min/r_max)² | constrictivity δ · constriction factor β (Holzer Eq 3 · Fig 15 사인 맞춤 a 0.3 · b 0.7) — **FULL/CF 는 δ 도 β 도 아니다** (영문 이름에 constrictivity 금지) · Wiedenmann Eq 11 σ_eff/σ₀ = εβ/τ_geo (p.1448 · 지수 전부 1 · 맞춤 0 · 원문에 'M-factor' 낱말 없음) · β_geo = (r_min/r_max)² 0.42–0.67 ≠ δ_elc 0.32–0.91 | `holzer2013_…` · `wiedenmann2013_…` |

- ⛔ **COMSOL Tortuosity 칸 = tau2** (√ 값 아님). 웹앱 · 내보내기의 "COMSOL/EIS input = τ_Lap,eff" 표기는 √ 값이라 그대로 넣으면 σ_eff 가 √tau2 배 과대 — 메인 리포 결함 `TAU-01` (P1) · 정정 방침 1저자 비준 2026-10-03 (결정 16 · 권고대로: 지금 표기 제거 · 이미 전달한 배포 v1 · v1.1 열 사전은 정오표 (값 불변) · v1.2 에서 문구 교체).  1저자 10-03: 지금까지 COMSOL 에 τ_Lap,eff 를 넘긴 적 없음 → COMSOL 런 소급 정정 대상 없음.
- 같은 시료에서 τ_flux / τ_geo = 1.24–1.59 (Tjaden 표 4·5) — 기하 τ 로 수송을 대신하지 않는다.
- 전고체 복합양극 tau2: Minnmann τ_ion² 2.40–130 (φ_NCM 25–61 %, SI Table S2) · Park 2020 측정 σ_eff 역산 4.3 / 11 / 21 (추세 전용) — Bruggeman 의 2.8–65×.
- σ₀ 기준이 문헌마다 다르다: Minnmann = 순수 SE 펠릿 1.6 mS/cm @25 °C (순수 τ² ≡ 1) · Park = 조성 의존식 (Table S1) · 우리 = σ_grain 3.0 (펠릿, CL-91). **tau2 를 비교하기 전에 σ₀ 를 맞춘다.**
- **혼합전도 AM 이면 σ_eff 역산 τ 는 기하가 아니다 (2026-12-08 · [Hong26ZrLS] `Fig. 3i,j` · `Fig. S22`)**: Li₂S 양극 (ZLS : KB : LPSC 40 : 40 : 20) 의 τ_ion 10.35 → 3.57 · τ_e 35.39 → 31.01 은 √(εσ₀/σ_eff) 꼴 (✎ τ²·σ_eff 가 두 시료에서 3–4 % 안: 이온 2.88 / 3.01×10⁻³ · 전자 7.63 / 7.95 S cm⁻¹ = 고정 εσ₀) — Li₂S 자체가 이온 · 전자 전도를 얻은 몫과 시편 두께 차 (이온 셀 L 0.835 → 1.483 mm · 전자 셀은 R 2.66 → 2.80 Ω 으로 오히려 늘었는데 L 0.127 → 0.182 mm 로만 σ 증가) 가 'tortuosity 감소' 로 읽혔다. ⇒ 문헌 τ 를 우리 tau 와 대조하기 전에 **AM 이 전도하는지 · 시편 두께가 같은지** 를 본다. 값 이식 금지 (Li₂S 전환형 · 우리 NCM 코퍼스와 다름).
- **TauFactor Python 판** (`tldr-group/taufactor` · MIT · © 2023 Isaac Squires — 카드 `taufactor_…` 는 MATLAB 2016 v1.10 + 1.424.0 대조만 다룬다): main `ac1a4d3` 의 `taufactor/solvers/classic.py` — L23 경계값 (−0.5, 0.5) · L46 `D_rel = mean_fl·Nx/|Δbc|` · L47–48 `tau = D_mean/D_rel` · L132 `D_mean = mean(vol_x)` (= 비연결 포함 **전체** 전도상 분율, `base.py:265–281`) · L70 `D_eff = D_0·D_rel` ⇒ **tau = ε·D₀/D_eff = 우리 tau2** (이진상; 다상은 L317 `D_mean = Σ VF·D`).  비관통: 반복 중 `tau = 0` (`classic.py:62–66`) → 수렴 시 `inf` (`base.py:194`) — ⚠ 수렴 전 `tau_t` 기록에는 비관통 원소가 0 으로 남는다 (0 을 '굴곡 없음' 으로 읽지 말 것 · 우리 규약 = N/A).  ε 는 복셀 합집합 분율이고 우리 φ_SE 는 구 부피 합 (겹침 이중계상) — 같은 '전체 상' 규약이지만 겹침만큼 다르다 (복셀 대조 시 같은 φ 로 다시 정규화).  커밋 `23cf471` (2026-10-02 · *"surface tau history"*) = 수렴 검사 (100 반복) 마다 `tau_t` 를 **항상** 기록 (옛 판은 debug 모드에서만 · 그때만 초기화) · 시험 `test_solver_records_tau_history_without_debug` · PR #135 (`ac1a4d3`) 로 main 병합 · **v1.2.1 (2026-01-13 · `14a7a50`) 에 없음 · HEAD `pyproject.toml` 도 1.2.1 = 미배포**.  ⇒ 복셀 수송 교차검증 (결정 11 의 복셀 ÷ 망 대조 · STEP3 τ) 에 쓸 때는 **1.2.1 다음 릴리스를 watch** 하고 판을 고정한다 (1저자 10-03 권고 · 메인 확인 = 클론 정적 읽기).
- 원문 오식: Minnmann 2021 Eq 4 인쇄본 역수 누락 (보고값은 φσ₀/σ_eff) · Landesfeind Table II Separion 행 내적 불일치 · Tjaden 표 4 Shearing 행 방법 표기.
- **10 편 추가에서 나온 것 (10-03)**
  - **EIS 표기는 연결형까지 적는다** (Siroma 표 2–4): 균질 1D 에선 T형 (관통 · DC L·z_A) 과 Z형 (차단 · 저주파 L·z_A/3) 이 같은 z_A 를 준다 → τ_e ≠ 관통 τ 는 균질 가정이 깨질 때만 생긴다.  "R_ion = 3·R_eff" 는 균일 r · c · z_C = 0 일 때만 정확 (2 층 3:1 예 ±37.5 % · 카드 §10) · 실험 앵커엔 고상 β 보정 (Pouraghajan: β 무시 시 [(1+β) − 3β/(1+β)] 배).  Minnmann 인쇄 식 [1] 의 앞계수 z_el² 는 이온 차단 (SS) 셀 판 — 이온 셀엔 z_ion² 판.
  - **기준 상태가 tau2 한 이름 아래 셋이다** — Park 2019 · 2020 (치밀 고유 σ = 1 · 문헌 입력 σ₀) · 펠릿 ≡ 1 (Minnmann · Kaiser · Hlushkou · Froboese — 펠릿 압밀이 서로 다르다: Kaiser · Hlushkou 276 MPa · 30 min · Froboese 732 MPa 고분자 · 복합체 Kaiser 392 MPa · 5 min) · 우리 (펠릿 σ₀ 3.0 위 Holm).  Froboese 순수 펠릿 τ = φ_pure 0.956 → 정규화 목표가 1 인지 φ_pure 인지도 사전등록 항목 (결정 4).
  - **연속체 tau2 ≥ 1**: Ender τ_FEM ≥ 1 (세 상) · Hlushkou 1.27 / 1.74 · Park 전부 · Holzer Eq 2 (일정 반경 원기둥 τ ≥ 1) → 우리 CF 가지 T < 1 (26/157) = 원기둥 bulk 산물 판정과 맞다 (결정 11).
  - **flux ÷ 기하 순서는 √ 척도에서 반례가 있다**: Ender √τ_FEM/τ_geom 0.71–0.87 · Holzer √τ_elc/τ_geo 0.76–1.46 (격막 8 점) → 위 Tjaden 1.24–1.59 를 일반 법칙으로 쓰지 않는다 · CF 결함의 근거는 T_CF < 1 (Wiener) 로 둔다.  Holzer 틀에서는 연속상 τ_eff/τ_geo 격차 자체가 협착 δ 다 → 웹앱 "Constriction overhead" 는 **접촉 (Holm) 협착 배수**로 읽을 수 없다는 뜻으로 한정.
  - **τ_e ↔ conventional 실측 셋**: Kaiser (ASSB · ε ≥ 0.4 에서 ±25 % · ε 0.3 에서 TLM ≈7× (판독) — 문턱 근처 갈림 1 사례) · Pouraghajan (액체 · 같은 전극 차 불확도 안 · 부호 섞임) · Landesfeind 2018 (EIS ÷ XTM 1.51–2.31 = CBD 해상도 차 · 정의 차는 강구에서 ≲ 4 %) → 결정 13 "부호 불정" 유지.
  - **Park σ₀ 조성식 (−4.45·10⁻³·ε_s + 4.64·10⁻³) 출처**: Froboese 2019 · Park 2019 · Park 2020 CEJ 셋 다 아님 (원문 전수 확인) → `[미확인]` · Park 역산 T = 추세 전용 유지.  Park 2020 CEJ 의 SE 는 **산화물 LLZO-Ta · 흑연 음극** · Park 2019 는 흑연 + LSTP 음극 — 우리 LPSCl/NCM 과 이전 한계.
  - **Holzer 2013 에 M-factor (ε·β/τ²) 꼴 · 지수는 없다** (기대와 다름) · 분해식의 τ_geo 는 1 승 (Eq 11 · Fig 16).  Froboese 는 고분자 (PEO:LiTFSI) + 비활성 유리구 모델계 · 입경비 효과는 공정 기공과 교란 → 메모 결론 ④ 의 "입경비 지배" 는 "방향이 맞는 후보 중 하나" 로.
  - **원문 오식 · 불일치 추가** (각 카드 §10): Holzer Eq 8 역수 · Eq 9 부호 · "β = 1.77" · Froboese 인쇄 τ 791 (재계산 ≈80 — 인용 금지) · Pouraghajan z_c/z_cc 뒤바뀜 · 유한 Z₀ 가지 (재유도 전 사용 금지) · Park 2019 σ_eff 본문 ↔ 그림 · Park 2020 CEJ Table S3 ↔ 그림 4 건 · Hlushkou 1.34 ↔ 1.365 · Ender 질량 열 합 · Landesfeind 2018 R_Ion 전극 수 규약 · κ-불변 평균이 2016 원문과 다름.
- **추가 10 편 (tortuosity_3 · 10-03 저녁) 에서 나온 것** — 결정 16 권고 변경 **없음** (10 편 모두 "no") · 메인 리포 부록 2 에 정리
  - **M-factor 원전 닫힘**: Wiedenmann 2013 Eq 11 σ_eff/σ₀ = εβ/τ_geo — 지수 전부 1 은 유도 가정 (Eq 5) 에서 나온 값이고 맞춤이 아니다 (p.1448).  위 "Holzer 에 M-factor 꼴 · 지수 없음" 다음 단계 = **원전에도 경험 지수는 없다** · τ_geo 를 τ_geo² 로 바꾸면 측정/계산 0.74–1.37 → 1.27–2.65 (카드 산술) · √τ_elc/τ_geo 원표값 **0.77–1.30** (8 점 중 2 점 < 1 — 위 Holzer 카드 경유 0.76–1.46 대체).
  - **Park σ₀ 조성식 출처 — Jung 2019 (Park [18b]) 에도 없다** (본문 10 쪽 + SI 10 쪽 전수 · S/cm 수치는 인용값 하나) → [18a–c] 어디에도 없음 = **출처 미상 모형 입력** (크기는 펠릿 수준) · Park 역산 tau2 = 추세 전용 유지.  Jung 의 ee-TLM: 복합체 이온 저항 중 입계 몫 91–93 % · 무코팅 40 h 숙성에 σ_i −59 % (LiNbO₃ −9 %) — 비-bulk 이온 항의 실측 크기 (계면 저항 트랙 · 펠릿 σ₀ 입계와 이중계상 주의).
  - **기준 상태 장부가 또 늘었다**: Kato = 같은 SE 냉간 펠릿 ≡ 1 (420 MPa · LGPS 3.2 ↔ 소결 8.3 mS/cm → σ₀ 만 바꿔도 τ 2.47 ↔ 6.48) · ε · q · 두께 = 기공 0 기준 (상자 기준이면 τ × (1−p)²) · Asano = 한 논문 안 σ₀ 4.0 ↔ ≈3.5 (×1.14) · Thorat · Malifarge · Morasch · Cooper = 액체 벌크 (또는 수송 입력 D = 1) · Wiedenmann = 순수 KOH 0.645 S/cm (표 기준 행 τ ≡ 1).  ⇒ tau2 비교 전 σ₀ 출처 · ε 기준 (고체/상자) · 두께 장부를 같이 적는다.
  - **EIS 는 연결형 · 경계형 · 방향까지 적는다**: Malifarge 해석식은 레일 대칭 (R_e ↔ R_i 를 바꿔도 같은 꼴) → 스펙트럼 하나로 이온/전자 레일을 못 가른다 = 독립 σ_el,eff 측정 필요 · Morasch 구배 전극 모의 −46…+66 % · 같은 전극 정/역 2.12× · Cooper 같은 τ·ε 인데 스펙트럼 다름 · 구배를 뒤집으면 폐쇄 저주파 실수부 ×3.1 · 1D 환산 −19/−23 %.  Kato 는 EIS 가 아니라 **율속 (용량–전류) · 옴 한계** 기반 tau2 (방법 내부 불일치 20–25 %).
  - **Bruggeman · COMSOL τ_F 관례**: Thorat τ = 1.8 ε^−0.53 (α 1.53 · γ 1.8 · κ_eff = κε/τ) — α 1.5 이면 τ_F = ε^−½ 와 같은 꼴 → COMSOL τ_F 칸 = tau2 (메인 결정 5 지지 · 배터리 인터페이스 GUI 캡처는 여전히 필요) · Bruggeman 배수: Malifarge 판상 흑연 2.3–3.7× · Kato 1.86 / 2.51 · Morasch 구배 방향만으로 2.00–4.25× (카드 산술).
  - **접촉 면적 (메인 결정 9 · LHS-25)**: Molerus 1975 인쇄 꼴은 σ = (F/d²)k(1−ε)/π (Eq 4 · d = 지름) — f = 4πR²p/(ZD) 는 그것을 F 로 푼 Arzt 판 (R = 1 이면 4πp/(ZD) · 4π 는 반지름과 짝) · "다이 압밀은 국소압으로" 단서는 Molerus 에 없다 (Arzt 문장) · 소성 접촉 A = F/p_f (p_f ≈ 3σ_f) = E3 꼴의 원전 · f = πδh 는 c² = 1 (기하 절단) → E2 값으로 쓰지 않는다.  Kakar 1967 D − D₀ = (3/2)D₀(a/R)² (Eq 6) · 실측 밀도 ≲ 0.71 (납 · 사파이어) 이라 Arzt 띠 (0.84–0.90) 의 c² 는 안 나온다 · 같은 부피 보존 모델로 D 0.84/0.90 c² 1.17–1.62 (Arzt 1.27/1.40 이 그 산포 안 · 카드 산술).
  - **전자 tau2 (메인 결정 14)**: Asano σ_e 가 SOC 0 → 50 % 에서 조성마다 ×26 / ×34 / ×45 → f_e 자체가 상태 의존 · σ₀ 메타에 AM SOC 필수 · 기본 인계는 f_el 만.  Malifarge β (전자 ÷ 이온 저항) 로 Minnmann 본문값을 보면 β ≈ 20 → 0.002 (CAM 25 → 61 vol%) — "AM 등전위" 가정은 질량비 80:20 이상에서만 6 % 안 (카드 산술).
  - **다른 카드 정정 후보 (이번 커밋에서 그 카드는 안 고침 · 새 카드 §10 에 근거)**: holzer2013 Archie m 배정 반대 (원문 ol 2.31 · wo 2.95) · τ_geo 평균 1.62 ↔ 원문 1.77 · landesfeind2016 Eq 4 [미확인] → 닫힘 · tjaden2018 41행 "AC + PI" (막은 PI 만) · nguyen2020 κ₀ 0.046 S/m 의 Thorat 귀속 (Landesfeind 2016 값) · nguyen2020 ref 42 "부록 eSCM 대응" (원문엔 Keiser · de Levie 대응) · arzt1982 "국소압" 귀속 (Arzt 문장) · minnmann2021 [27] "49 vol% 최적" · cronau2022 [22] "입경 감소 성공" (Asano 원문에 없음) · kim2025 · interfacial_impedance 의 "Morasch R_int/R_i" = **Morasch 2021** (JES 168 080519 · 정본 카드 없음) · park2020 §4 · froboese §8(f) "[18b] 미대조" → 대조 완료 (값 없음) · mcgeary1961 단순입방 53.36 ↔ π/6 = 52.36 %.
  - **원문 오식 추가** (각 카드 §10): Kato Fig 1 (b)/(c) 표지 뒤바뀜 · 15.7 ↔ 15.8 mAh/cm² · Cooper p.685 저주파 극한 서술 · p.686 단위 · Morasch st 위상 극소 본문 39.1° ↔ 그림 ≈33.6° · Wiedenmann 14 건 · Jung 그림 2b ↔ 2c 이온 합 7.7 % · Thorat Stephenson γ 18 ↔ 21 · Kakar 능면체 0.65560 (0.65600 이 맞음).
- LHS-25 (접촉 면적 합의 표면 한도): Arzt 1982 는 impingement 이후 규칙을 주지 않는다 — 후보 A (입자별 표면 예산) · B (라게르 면 상한) 는 `arzt1982_…` §LHS-25.

> 2026-10-13 추가 — `lee2026_unveiling_ptfe_dry_electrode_digital_twin` — "tortuosity" 2.16 · 1.75 = 무작위 Li⁺ 경로 20 개 평균 길이 ÷ 25 µm = τ_geo (최단 경로 아님).  같은 논문 FV σ 로 tau2 = 5.34 · 3.42 → tau2/τ_geo² = 1.14 · 1.12.  실측 기준 7.8 · 4.9 (σ₀ 1.0 가정).
> 2026-10-13 추가 — `miss2026_pressure_tortuosity_composite_cathode_coating` — 압력별 τ_eon · τ_ion 은 tau2 꼴이지만 σ₀ = 같은 압력의 순수 펠릿값 · φ = 공극을 뺀 명목값 → 우리 tau2 와 나란히 놓지 않는다 (기준 상태 다름).  τ_eon 한 자릿수 하락 (pc 무코팅 ≈ 1000 → 51 [판독]) · τ_ion ≈ 3.4 → 2.6 [판독].
> 2026-10-13 추가 — `nakamura2020_dry_coating_ncm_li3ps4_core_shell` — 원문 τ = Φσ_B/σ_eff = tau2 · 복셀 5.49 (코팅) / 8.86 (혼합) · 측정 σ (압분 펠릿 σ₀) 로는 3.3 / 5.5 [카드 산술].
> 2026-10-13 추가 — `kim2023_mechanofusion_ncm811_lpscl_core_shell_intimate_contact` — 원문 τ²_ion = tau2 · 2.21–4.28 (같은 분말 σ_bulk 1.40 mS/cm) · 계산 기공 36.6–42.4 % 를 20 % 로 놓으면 ≈3.3 · 3.0 [카드 산술].
> 2026-10-13 추가 — `kim2024_optimal_cathode_composite_mechanical_mixing_se_coverage` — 원문 "Ionic tortuosity τ" = tau2 · 8.62 · 9.65 · 20.8 (σ₀ = 문헌 1.7 mS/cm).
> 2026-10-13 추가 — `otani2023_ionic_conductivity_path_resistance_separation_model` — τ_macro (β 1.5) × τ_micro (β 4) = tau2 꼴 · 순수 LPSCl 층 공극 30 % 에서 저하 ≈3 = 경로 ≈1.2 × 접촉 면적 ≈2.5.
> 2026-10-13 추가 — 건식 공정 묶음 종합 — 같은 정의의 tau2 가 랩마다 갈린다 (Kim 2023 2.21–4.28 · Nakamura 2020 5.49–8.86 · Kim 2024 8.62–20.8) — 이 폭이 우리 ps45 Hertz 5.03–7.24 ↔ Tabor 2.78–4.12 차이보다 크다 → 같은 날 같은 분말 대칭셀이 필요.

> 2026-10-13 추가 — `gandla2026_layered_cathode_degradation_diagnostics_review` — 'tortuosity' 4 회 사용 · 정의 0 회 — 기하 τ 인지 수송 tortuosity 인지 [미확인].
> 2026-10-13 추가 — `kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation` — τ = R_ion·A·k·ε/(2d) (Landesfeind 대칭셀식) = 우리 tau2 (수송 tortuosity) · 본문 "18.6 % 경로 길이 감소" 는 tau2 를 길이로 읽은 오용 (√ 비 −9.7 %).
> 2026-10-13 추가 — `pan2026_thesis_rate_capable_energy_dense_cathode_composites` — μCT 0.5 µm + OpenPNM 기공상 τ 1.10–1.35 · τ = 2.17 − 2.48ε (R² 0.89, 9 점) = 기하 τ (τ_geo 부류) · 수송 tortuosity (tau2) 아님.
> 2026-10-13 추가 — `kissel2026_mechanofusion_derived_cathode_composite_microstructures_scalable` — 전부-코팅 80:20:0 의 DC σ_ion 0.018 / LIC 0.743 mS/cm → 수송 tortuosity ≈11–13 (φ_LIC 0.314 · 공극 0–10 % 가정 · 카드 산술 · LIC|LPSCl 계면 미보정 → 상한 쪽).
> 2026-10-27 추가 — `zhou2026_gyroid_structural_electrolyte_stiffness_ionic_tradeoff` — 원문 'tortuosity' τ_i = ε/κ̄_i (Eq 19 · κ̄ = V_cell 정규화 Eq 16–18) = 우리 tau2 (수송 tortuosity · 'factor' 낱말 없음 = Thorat 꼴) · 등방 (1:1:1) 시트 자이로이드 1.57 (ε 0.9) → 2.29 (ε 0.2) · 이방 (공극 60 %) 1.07–5.70 · 매끈한 연속 채널 기준선 (φ ≈ 0.3) = 1.80 (네트워크형 · 카드 재현) – 2.14 (시트형) · 등방 연속체 HS 하한 (3−φ)/2 ≈ 1.35 → 우리 ps45 CF 7:3 1.282 · 10:0 1.247 은 그 아래 (원기둥 bulk 과전도 ↔ 압밀 z 접촉 이방성 미분리 [추정]) · 눌린 (4:4:1) 기하만으로 z tau2 5.70 = 협착 없이 우리 FULL (5.0–7.2) 크기.
> 2026-10-27 추가 — `wolf2026_extruder_vs_batch_mixing_core_shell_dry_sulfide_cathode` — 원문 "electrochemical tortuosity" τ_ionic 14.6 / 39.6 (식 S7 · SI 미입수 → 정의 미확인) = 대표 스펙트럼 하나의 그림 안 값 · tau2 꼴이라면 함의 σ₀ ≈1.1–1.2 mS/cm · τ 비 2.71 ↔ σ 평균 비 3.05 [카드 산술].
> 2026-10-30 추가 — `yano2026_se_psd_width_ionic_tortuosity_dem` — 원문 τ_eff = √(φσ₀/σ) = 우리 tau (√ 값 · 제곱 = tau2) 2.15 → 6.72 (볼밀 분말 0 → 30 wt%) ↔ 같은 PSD 의 EDEM-EEPA DEM 침대 A* 최단 경로 τ_geo 1.14–1.17 거의 불변 (경로당 입자 수 20.5 → 26.3) · 입계 항 αN 을 더한 τ* (α = 0 wt% 실험값에 맞춤) 는 30 wt% 급등을 못 따라간다 — 기하 τ ≠ 수송 tortuosity 의 실험 + DEM 사례.
> 2026-10-30 추가 — `yadav2021_lpscl_sieved_psd_impedance_tortuosity` — 체 분급 LPSCl (<20 · 20–50 · 50–150 µm) 복합양극의 원문 τ = √(ε·σ_SE/σ_cc) = 우리 tau (√) 2.48 · 2.44 · 1.98 → τ² (= tau2) 6.15 · 5.95 · 3.92 · 큰 등급이 순수 SE σ (0.40 → 1.46 mS/cm) · 복합 σ (2.2 × 10⁻⁵ → 1.1 × 10⁻⁴ S/cm) 모두 높다 — 식으로 역산한 ε 0.336 → 0.301 이 치밀도와 반대로 움직여 ε 규칙 미기재 (τ 상대값이 규칙에 의존).
> 2026-10-30 추가 — `stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity` — 차단셀 EIS-TLM 식 (3) τ² = 우리 tau2 (수송 tortuosity · φ = 14 % 공극 가정) · 조립 직후 τ²_LPSC 9.63 (70) · 15.62 (80 wt%) · 멱법칙 a_LPSC 2.365 → 첫 충전 중 2.7 (COMSOL 을 EDXRD 에 맞춤) — ⚠ 카드 검산: Table S8 이온 τ² 는 식 (3) 에 NMC 부피분율을 넣은 값과 일치 · ε_LPSC 로 다시 내면 40–80 wt% 에서 8.4–9.2 로 거의 평평.
> 2026-11-06 추가 — `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` — Fig. 7d 축 'Tortuosity factor' = 본문 'geometric tortuosity' 2.58 · 1.76 (GeoDict · SE 상) · 왼쪽 축 'Effective diffusivity (m² s⁻¹)' 인데 값 0.060 · 0.128 은 무차원 f · 인쇄 τ 는 tau2 (φ/f ≈4.3–4.7 · 2.4–2.5 [카드 산술]) 꼴과 안 맞고 √(φ/f) 꼴에 가깝다 · τ² × f = 0.40 이 두 침대에서 같다 (상자 SE 분율로는 안 나오고 고체 중 SE 몫 ≈0.46 [판독] 에 가깝다) · 같은 그룹 Alabdali 2023 은 τ = √(η/D_eff) — 우리 표에는 'tortuosity factor' 이름을 옮기지 않는다 (정의 미확인 τ).
> 2026-11-10 추가 — `alharbi2026_coupled_design_ultrathin_composite_se_review` — (SE 축 카드 · 미심사 프리프린트 리뷰 · 고분자–산화물 복합막) 식 (2) σ_eff = σ_bulk·(ε/τ) 의 τ 를 'tortuosity factor' 라 부르면서 정의는 '실제 경로 ÷ 최단 기하 거리' (= τ_geo 꼴) 로 적는다 — 꼴 (ε/τ) 은 tau2 · 말은 기하 τ 인 이름 · 정의 혼용 사례 · 값 0 (tortuosity · 퍼콜레이션 문턱 수치 없음 · DEM · 모형 0) → 정의 인용 대상 아님.  바인더 · PTFE · 건식 · 치밀화는 본문에 0 회.
> 2026-11-12 추가 — `jeong2024_operando_densification_chemomechanics_se_size_composite_cathode` — 모델 식 (6) **k_eff = k ε_SE/τ_SE** (τ · 활성 면적 = 직접 수치 모사 · Naik 2022) → τ 는 우리 **tau2 (수송 tortuosity) 자리** · 표 S1/S2 τ_x/y/z 2.23 / 2.96 / 3.40 (SE ≈1 µm) · 2.23 / 3.82 / 3.90 (3–5 µm) · 그런데 같은 SI 의 "Table 1. Tortuosity Measurements" 는 **다른 숫자** (2.04 / 2.75 / 3.33 · 2.20 / 3.33 / 3.67) 이고 방법 · 상 · 두께 축이 없다 → 기하 τ 인지 수송 tortuosity 인지 [미확인] — 두 벌을 한 표에 섞지 않는다 (같은 이름 다른 양).
> 2026-11-12 추가 — `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` — τ_geo 정의 사례: μ-CT 이진 영상의 SE 복셀 그래프 (6-연결) · Dijkstra 최단 경로 ÷ 직선 거리 · 'quasi-Euclidean 과 city-block 의 평균' (SI Note 1 · Chen & Zhao [26] 방법) — 봉우리 1.20 (76.2) → 1.15 (255) → 1.10 (510 MPa) [판독] (본문 '1.24 → 1.1') · 분할 '입자' 등급 (해상도 아래 상 제외) 위의 값 = 수송 tortuosity (tau2) 아님 · 키 `tau_geo_SE_dij` 쪽.
> 2026-11-12 추가 — `lu2020_insitu_nanoct_calendering_microstructural_evolution` — 원문 *"Tortuosity, also called tortuosity factor"* · SI 식 (3) Q_p/Q_b = ε/τ · TauFactor ⇒ 인쇄 'tortuosity' = 우리 **tau2** (수송 tortuosity · √ 아님) · LIB 양극 **기공상 3 상 (탄소-바인더 포함) · 누른 채**: 큰 입자 전극 2.58 → 2.94 → 4.65 → 8.79 (압축 0 → 22.5 % · 기공률 0.330 → 0.190) · 작은 입자 전극 2.32 → 2.73 → 3.55 → 7.56 (0 → 24 % · 0.350 → 0.195) [판독 · Fig 3I — 표 인쇄값은 2.58 · 8.85 · 롤 압연 8.34] · τ = ε^−α 의 α 0.80–0.86 → 1.24–1.31 [카드 산술] · 합성 구조에서 탄소-바인더를 넣으면 τ 가 2.1–2.6 배 (ε 0.36 → 0.24 포함 · Fig S4) · 방향 · 경계 조건 미기재.  ⚠ 이온 통로가 **기공** 이라 압밀이 τ 를 올린다 — SE 가 통로인 전고체 (압밀이 통로를 잇는다) 의 값 · 방향 근거로 쓰지 않는다.

> 2026-11-12 추가 — `benhadjali2025_cgmd_calendering_to_3d_electrochemistry_assb_cathode` — 식 (7) **τ_g = √(φ_SE/D_eff)** (D_eff 를 D_bulk = 1 m² s⁻¹ 로 정규화 → f) 를 *"geometric tortuosity"* 라 부른다 = 우리 **tau** (√tau2 · flux τ) · 최단 경로 τ_geo 아님 · 식 (9) *"McMullin number"* N_M = D_eff/D_bulk = δ_ion/δ_bulk = **f** (문헌 N_M = 1/f 의 역수 — COMSOL 예제와 같은 쓰임) · tau2 = τ_g² ≈ 104 · 38.6 · 18.5 [카드 산술] · ★ 같은 그룹 2026 판 (`benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` §6 · §7-3) 의 '정의 미확인 τ' 가 √(φ/f) 꼴에 가깝다는 그 카드의 산술을 이 논문의 인쇄 식이 뒷받침한다 (2026 판 자체의 정의는 여전히 미확인).
> 2026-11-12 추가 — `koenig2023_wet_milling_se_ion_tortuosity_composite_cathode` — 원문 *"effective ion transport tortuosity"* τ_eff = (σ_ion,electrolyte/σ_ion,eff)·ε_SE (식 9) = 우리 **tau2** (수송 tortuosity · 'factor' 낱말 없음 · √ 아님) · ε_SE = 공극 포함 전체 부피 기준 · **기준 상태 = 각 SE 의 자기 펠릿** (392 MPa 90 s 제조 · 98 MPa 측정 · σ₂₅ 외삽 4.43 · 1.09 mS/cm) — LWM 의 σ₀ 선택은 원문에 없고 그림 S6 호 높이 근사로 1.09 [카드 산술] · ⚠ **정규화 함정**: ε_SE ≈0.235 의 τ 하락 4.4 배 중 ≈94 % (로그) 가 σ₀ 하락 (같은 HDM σ₀ 로 보면 LWM 32.5 ↔ HDM 35.4) · 같은 그림 4 의 Minnmann LWM 점은 밀링 전 σ₀ (1.6) 기준 [다른 카드 `minnmann2021_…`] → 기준 상태 장부: Minnmann = 밀링 전 펠릿 ≡ 1 · Miß 2026 = 같은 압력 펠릿 ≡ 1 · König = SE 마다 자기 펠릿 ≡ 1.
> 2026-11-12 추가 — `choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition` — 원문 tortuosity = **중심점 경로 L/H = Σd(i)/(z(n) − z(0))** (그림 2 식 · 연속 FIB 단면에서 상 단면 중심점 사이 거리의 합 ÷ 쌓은 길이 · 축 · 조각 규칙 SI [미확인]) · SE 6.42 · AM 6.19 · 기공 13.23 · 분해 기공 19.93 · 24.67 — 기하 꼴 정의인데 바로 Bruggeman τ = ε^−0.5 · σ_eff = (ε/τ)σ (tau2 자리의 식) 에 연결한다 (같은 이름 다른 양 · Bruggeman 의 3.9–5.1 배 [카드 산술]) → 최단 경로 τ_geo · 수송 tortuosity tau2 어느 열에도 넣지 않는다 (이름 = '중심점 경로 tortuosity (L/H · 기하)') · ε/(L/H) 로 낸 f (SE 0.066) 도 쓰지 않는다.  같은 논문의 'TPB' = two-phase boundary (반응 계면 문헌의 triple-phase 와 다름).
> 2026-11-12 추가 — `benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode` — SE *"geometric tortuosity (τ)"* = GeoDict **DiffuDict** (확산 해) 값 · **정의식 미인쇄** · C/10 방전 한 번 뒤 7.736 (부피 변화 없음) · 8.182 (9 MPa) · 7.765 (68 MPa) — 같은 그룹 1 편 (`benhadjali2025_…`) 의 τ_g = √(φ_SE/D_eff) 와 같다면 우리 **tau** · tau2 (수송 tortuosity) ≈ 59.8 · 67.0 · 60.3 [카드 산술 · 정의 가정] · ⚠ **같은 '압연 20 %' 구조의 바탕값이 다르다**: 7.736 ↔ 1 편 Cal20 6.21 [판독] ↔ 원 구조 논문 6.1 [다른 카드 `alabdali2023_…`] (24–27 % 차 · 원문 설명 없음) → 같은 그룹의 τ 를 견줄 때 구조 판 · 메시 · 상태 (방전 뒤 기하) 를 숫자로 적는다.
> 2026-11-16 추가 — `kashkooli2016_nanoxct_lfp_multiscale_rev_tortuosity` — 원문 이름 'tortuosity' ('factor' 낱말 없음) · 식 (4) **D_eff = Dε/τ** → 우리 **tau2** (수송 tortuosity · √ 아님 · TauFactor Eq 1 과 같은 정의) · 표 2 τ_avg (전해질 2.2472 · 고체 1.7311) = 세 방향 **조화평균** (2.2471 · 1.7308 ↔ 산술평균 2.2559 · 1.7355 [카드 산술]) = 방향별 f = ε/τ 의 산술평균 · 원문은 평균 규칙을 적지 않는다 · 열전도 유사 (균일 비다공 시료와 비교) · 계산 정육면체 1.5 µm (REV 750 nm 와 다름) · 같은 τ 를 κ_eff · σ_eff 에도 (*"tortuosity is a geometric characteristics of the electrode"*) · 전해질 2.08–2.43 은 같은 방법 Cooper 2014 LFP 의 κ (= τ²) 2.19–3.32 띠 (tjaden2018 표 · 2 차 인용) 쪽 → tau2 해석과 맞음 · 방향 평균 규칙을 값과 함께 적어야 하는 사례.
> 2026-11-16 추가 — `ge2022_xct_initial_structure_dem_calendering_nmc333` — 원문 τ_Pore+binder · τ_Pore = 'tortuosity factor' · 식 (31) **D_eff = Dε/τ** (TauFactor) → 우리 **tau2** (수송 tortuosity · √ 아님) · 기공 (액체 전해질) 상 · 복셀 0.5 µm · DEM 구조 ↔ Ebner CT 를 같은 연산자로: 1.28 · 1.38 · 1.45 · 1.74 ↔ 1.35 · 1.36 · 1.44 · 1.66 [판독 Fig 12] (0 · 300 · 600 · 2000 bar) · 바인더를 수준집합으로 생성한 τ_Pore 1.78 → 3.81 [판독 Fig 13c] · 맞춤 τ_Pore+binder = 1.02 ε^−0.53 · τ_Pore = 0.885 ε^−1.068 [인쇄] · ⚠ 같은 DEM 구조의 τ_Pore+binder 가 Fig 12 ↔ Fig 13c 에서 1.74 ↔ 1.63 (2000 bar) · 'mono-sized' 라 부르나 다분산 · 기하 τ_geo = L_e/L₀ (식 32) 는 정의만.
> 2026-11-16 추가 — `ebner2013_srxtm_nmc_cathode_microstructure_open_dataset_segmentation` [Ebner13] — **tortuosity 를 계산하지 않았다** ('tortuosity' 8 회 = 동기 · 가능성 · 제안 · 결론 *"electrode tortuosity can be quantified following the method developed by Vijayaraghavan et al. for computer generated microstructures"* [7]) ⇒ τ 인지 tau2 인지 가를 것 없음 · 주는 것은 영상 기공 ε 의 정의 (식 1 · 질량 환산) 하나 · landesfeind2018 카드 L53 · L394 가 그 논문 ref 2 (= 이 논문) 에 기대한 'XTM τ 의 식 · 척도' 는 여기 없다 (같은 그룹 2014 논문 = 그 카드 ref 11 쪽 몫 [카드 추론] · Landesfeind XTM 복셀 325 nm ↔ 이 논문 0.37 µm = 다른 촬영).
> 2026-11-16 추가 — `sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` [Sonzogni24] — **tortuosity 를 계산 · 이름하지 않았다** (서론 한 번) · 식 (21) λ_ion^FFT ∝ ελ_electrolyte (계수 '≃0.51' · 그린 선 = 5.61 ε mS/cm → 전해질 10 mS/cm 면 0.561 [카드 산술]) → 우리 말로 f = 0.561 ε · **tau2 (수송 tortuosity) = ε/f = 1.78 일정** (인쇄 계수면 1.96) · 점마다 (1 m/min · 구역 ε 가정) Z 1.69 → 1.84 · X 1.58 → 2.09 · Y 1.57 → 2.17 [카드 산술] — 액체 전해질 기공 상 · DEM 구조 위 FFT (중심 규칙 · 복셀 0.17 µm) · √ 값 (τ) 없음 · 면내 tau2 가 Z 보다 더 오른다.
> 2026-11-16 추가 — `siroma2016_ac_impedance_tlm_electron_electron_connection_effective_conductivity_assb` — **원문에 τ 가 없다** ('tortuos' 0 회 · σ_eff 만) · kaiser2018 카드 L157 · L393 의 'Siroma τ ≈3 → ≈10 (ε 0.5 → 0.3)' = Kaiser 식 2 τ_eff = εσ_SE/σ_eff = 우리 **tau2** (수송 tortuosity · √ 아님) 를 Siroma 표 S1 (NCM σ_ion · 맞춤 모형 (a)) · SE 펠릿 σ₀ 5.5 × 10⁻⁴ S/cm · **공칭 고체 SE 부피분율** (기공 0 가정 · 30 MPa 펠릿 기공 미보고) 로 계산한 값 → 3.09 · 5.52 · 10.4 로 재현 [카드 산술] · 같은 논문 그림 6 (b) 로는 3.71 · 7.08 · 17.1 · 흑연 (그림 6 a · Z형 + (1/3) R_ion) 4.81 · 11.6 · 19.1 → 옮길 때 **판본 (그림 / 표) · 맞춤 모형 · 연결형 (Z · T) · φ 기준 · σ₀** 를 함께 적는다 · 원문 r_ion = TLM 이온 줄 z_A 하나 (균질 1D 면 Z형 식 (7) 과 T형 식 (18) 이 같은 z_A — 위 10-03 메모 그대로) · Z형 식 (7) 에서 전자 저항을 무시하면 α = (1 − K + K²)/(1 + K) 배로 읽힌다 (K = r_e/r_ion · K < 2 에서 과소 · 최소 0.464 @ K 0.732 · K > 2 면 과대 [카드 산술]) → τ_e 행 (Siroma Z/E형 L·z_A/3) 의 전자 저항 0 가정에 붙일 한정어.
> 2026-11-22 추가 — `park2022_am_shape_size_pressure_tortuosity_electron_blocking_al2o3` [Park22] — 원문 'tortuosity (τ)' = 식 (2) **τ = (σ_electrolyte/σ_eff)·ε** (출처 [39] Kaiser 2018) = 우리 **tau2** (수송 tortuosity · 'factor' 낱말 없음 · √ 아님) · σ₀ = 1.74 mS/cm 고정 (출처 · 조건 미기재) · 원문은 기하 정의 식 (1) (경로 길이 비) 와 *"identical"* 이라 쓴다 (일반적으로 같지 않다) · 'Bruggeman 계수' = τ = ε^−α (전인자 1) 꼴 — σ = σ₀ε^β 의 β = 1 + α · Froboese τ = γφ^(1−α_F) 의 α_F = 1 + α · 인쇄 'approximately 3.13' (섬유 · ε_SE > 0.45) ↔ 그려진 점선 ≈ε^−2.78 [판독] · 그림 9c α 는 ε 0.32 고정으로 그림 9a τ 에서 다시 나오지 않는 점 다수 (ε 고정이면 α 는 ln τ 의 재표현) — α 를 옮길 때 꼴 · ε 기준 · 전인자를 함께 적는다.
> 2026-11-22 추가 — `kwon2024_low_resistance_dry_ptfe_lfp_thick_electrode` [Kwon24] — 그림 5c 'Macmullin number (N_m)' · 'Tortuosity (τ)' (범례 철자 'Tortusity') 막대: 정의식 미인쇄 (참고 [35] Zhu 2022 · [36] Hossain 2020 · 카드 없음) 인데 두 전극 모두 τ = ε·N_M 을 판독 정밀도 안에서 만족 (22.29 × 0.395 = 8.80 · 4.34 × 0.382 = 1.66 [카드 산술]) → 원문 τ = 우리 tau2 (수송 tortuosity · Landesfeind 꼴) · N_M = 1/f · 'tortuosity factor' 낱말은 원문에 없다.
> 2026-11-23 추가 — `sun2026_fff_printing_extruded_filament_sph_dry_electrode_preprint` [Sun26FFF] — 원문 *"geometry-referenced tortuosity factor"* τ_Y = ε_tot·G_hom,Y/G_diff,Y (식 23 · G_hom = 같은 분석 영역 · 같은 확산 접촉면에 D₀ 를 고르게 준 기준 · 상자 아님) = 우리 **tau2** (수송 tortuosity · √ 아님) 꼴 — 단 ε 자리에 가정 몫 (BC 나노 공극 10 %) 을 더한 ε_tot 를 쓰고 BC 의 D/D₀ = 0.1^1.5 · 값 1.728–1.823 (그림 8a 인쇄 18 값 · 두께 방향 Y 하나) · f = ε_tot/τ_Y = 0.235–0.252 [카드 산술] · 원문 *"it is neither a direct path-length ratio nor a measure of electrolyte access to all reacting surfaces"* (p.34 · Nguyen 2020 [44] 인용) · ChemRxiv 원고 · 동료 심사 전.
> 2026-11-23 추가 — `vanpeene2026_4d_nano_holotomography_dvc_graphite_silicon_chemomechanics` [Vanpeene26] — 식 (1) **D_eff = D·ε/τ** (*"standard definition of the tortuosity factor"* · 인용 [63] = `nguyen2020_electrode_tortuosity_factor` — 제목부터 그 '관습' 정의가 다공 전극 수송에 맞지 않는다고 하는 논문 [카드 관찰]) · TauFactor · 기공상 정상 확산 (62 × 62 × 40 µm³ · 복셀 50 nm) = 우리 **tau2** (수송 tortuosity · √ 아님) · 두께 방향 3.31 → 3.83 (5 mV) · 3.86 (0.122 V) → 3.51 (1 V) · 면내 2.38 → 2.68 → 2.40 [원자료 MOESM12] · *"McMullin number of 9.4"* = τ/ε = 1/f (3.3125/0.353 = 9.38 [카드 산술]) · ⚠ ε (기공 35.3 %v) 에 CBD–Si 군집 (해상도 밑 Si · 바인더 · 탄소) 이 들어 있다 (SI 주석 4) · 기하 τ_geo = L_geodesic/L_Euclidean (식 3 · 면내 1.21 · 두께 1.36 · SI 표 1) 은 따로 · '빠른 기하 경로' = τ_geo < 1.2 인 기공 복셀 다발 (9 → 3 → 13 개 · 새 기하 기술자) · 해상도 · 시료별 τ 표 (SI 표 1 · 2: 257 ↔ 50 nm · 건조 ↔ 젖음 · operando ↔ 빔 밖 2.25/3.02) · 반응–확산 결합 무시 (C/6 · SI 주석 5).
> 2026-12-01 추가 — `ogihara2012_porous_electrode_eis_symmetric_cell_ionic_resistance_tortuosity` [Ogihara12] (N. Ogihara · S. Kawauchi · C. Okuda · Y. Itou · Y. Takeuchi · Y. Ukyo, *J. Electrochem. Soc.* 159 (2012) A1034–A1039 · 실험 (대칭 셀 EIS) + 유한 길이 원통 기공 전송선 · 액체 LIB) — **원문에 τ 가 없다** ('tortuos' 0 회) · 위 표 τ_e 행의 **입력 R_ion 을 재는 법의 실험 원형**: 같은 전위의 양극 두 장 대칭 셀 · 차단 (SOC 0 %) 이면 고주파 절편을 뺀 뒤 저주파 수직 가지까지의 실수축 **폭 = R_ion/3** (사선 길이 · 원점 절편 아님 · 위 표 Siroma Z형 저주파 L·z_A/3 와 같은 1/3) [인쇄 식 (2) · 그림 2 · 5] · 반응 (SOC 50 %) 이면 저주파에 R_ct 반원이 붙고 ≈20 Hz 위는 두 스펙트럼이 겹친다 · E_a,sol 14.9 · E_a,ion 16.3 · E_a,ct 57.6 kJ mol⁻¹ (LiNiO₂ 계 · 1.0 M LiPF₆ 탄산염) [인쇄 표 I] = 기공 이온 저항과 전하 이동이 온도 의존으로도 갈린다 · 우리 쪽 [카드 산술 · 추론]: 단전극 R_ion (대칭 셀이면 두 전극 몫을 나눈다) → σ_eff = h/(S·R_ion) → φσ₀/σ_eff = 우리 **tau2** 꼴 (규약 비준 10-03) — 다만 액체 셀의 φ 는 전해액이 찬 기공 분율이고 우리 복합체의 φ 는 φ_SE (이 절 머리) 다: 고체 복합체의 빈 기공 분율을 같은 φ 로 넣으면 전도상이 바뀐다 · ⛔ 액체 전해질 · LiNiO₂ 계 한 전극 · τ · N_M 수치 0 · 두께 계열 · φ · h 수치 [미확인] · 압밀 · 기공률 · 고체 전해질 결과 없음 · 'R_ion = 3 × 폭' 은 균일 기공 · 이중층 경계 가정 (위 Siroma 줄의 단서와 같다).

> 2026-12-06 추가 — `vajja2027_image_based_tortuosity_bayesian_regression` [Vajja27] (J. V. R. Vajja · B. C. Chang · M. Sudarshan · A. L. Garner · V. Tomar, J. Energy Storage 187 (2027) 126092 · 영상 대리 모형 (Bayesian 선형 회귀) + TauFactor · 12-06 Claude API 묶음) — 원문 τ = Eq. (3) τ = εF_cv/F_p (D_eff/D = ε/τ) = 우리 **tau2** (수송 tortuosity · √ 아님) · 말 정의는 경로 비 (p.1 · p.2) 인데 계산은 factor — 둘에 같은 기호 τ · NMC532 **기공 상** (액체 전해액 · SE 상 아님) · 잠근 holdout 32 개 RMSE 0.1677 (Bayesian) ↔ 다공도만 쓰는 보정 Bruggeman 0.1648 · 실측 2 개 0.6026 ↔ 합성 30 개 0.0761 (Table 4 · 5) → **다공도 1 매개 기준선이 영상 ML 과 동률** = 우리 LHS ML 보고에 다공도-only 기준선을 같이 둘 근거 · ⚠ Eq. (8) τ = ε^−α 인데 Fig. 8 곡선 · RMSE 는 ε^−α/2 꼴 (카드 §14 · [판독]).
> 2026-12-06 추가 — `dahari2026_calendering_microstructure_rate_data_fused_imaging` [Dahari26] (A. Dahari · N. E. Courtier · … · A. A. Franco · S. J. Cooper, ChemRxiv 10.26434/chemrxiv.15013086/v1 (2026-11-30 · 동료 심사 전) · PFIB-SEM + micro-XCT 데이터 융합 + TauFactor 2 + DFN (PyBaMM · PyBOP) · 12-06 Claude API 묶음) — 전해질 τ = TauFactor 2 유속 풀이의 tortuosity factor = 우리 **tau2** (CBD 아래-해상 기공을 10 % 전도상으로 포함) · NMC111 Cal0 → Cal30 (두께 90.9 → 61.2 µm) 에서 1.67 → 2.73 (Table 2 [인쇄]) · Bruggeman 보다 24–52 % 크고 압축할수록 차가 커진다 [카드 산술] · DFN 분리막 'τ_sep ≈ 4.1' (Table 1) 은 Bruggeman 지수 1.5 의 MacMullin 꼴 — 같은 기호를 섞지 않는다 · ⚠ 미세구조 값 묶음이 Table 2 ↔ Table 1 · Fig. 6 · 8 에서 어긋난다 (Cal0 σ_eff 6.60 ↔ 4.6008 S m⁻¹ · τ 1.67 ↔ 1.7011 · 카드 §14) · 우리 압축 침대 검증 표적 = 두께 · 3 상 분율 (Table 2) · AM 면적당 등가 두께 보존 34.3–35.0 µm [카드 산술] · 압력 미보고 → 변위 제어로 맞춘다.
> 2026-12-08 추가 — `nam2026_particle_packing_theory_assb_composite_electrode` [Nam26Pack] — 원문 τ (Eq. 10 · Table S8 · Fig. 3b · 4d–g) = Porespy `tortuosity_fd` 의 φ_eff·D_bulk/D_eff (저자 코드 commit daf6e61a 로 확인 · D_bulk = 1 · φ_eff = 입출구를 잇는 관통 영역 분율) = 우리 **tau2** (√ 아님) · 2D 래스터 · x · y 따로 (표 값이 어느 축인지 [미확인]) · 'w/o void' τ = 비-CAM 전부 전도 · NetworkX 'local tortuosity' = 골격 최단 경로 ÷ 임의 한 쌍 직선 거리 → τ_geo (`tau_geo_SE_dij` · 경로 ÷ 두께) 아님.

> 2026-12-08 추가 — `patra2026_imaging_segmentation_reconstruction_transport_review` [Patra26] — 원문 tortuosity = *"the ratio of the favored length of fluid paths to the straight-line distance"* (p.34 · 기하 정의 · 식 없음) 인데 같은 절에서 Vijayaraghavan [132] 의 유속 기반 거시 tortuosity, 다른 절에서 PuMA [121] · TauFactor [127] · [8] · [133] 의 'tortuosity factor' 를 같은 낱말로 쓴다 — τ / τ² 구분 없음 · 값 0 개 ⇒ 표에 넣을 양 없음 · 리뷰 경유 τ 는 원 논문 식에서 tau2 / τ_geo 를 가린다 (TauFactor = tau2 · `taufactor_tortuosity_factor_tomography_tool`).

> 2026-12-21 추가 — `hu2027_stochastic_gamma_random_field_czm_interface_decohesion_nmc811_lpscl_cathode_stress_degradation` [Hu27Stoch] — 원문 τ = 식 (29) τ = ∫_Ω (1 − j/‖j‖·d) dV (흐름 방향이 기준 방향에서 벗어난 정도의 영역 적분 · '무작위장의 굴곡도') — **우리 tau1 (경로 길이비) · tau2 (수송 · ε/τ) 어느 쪽도 아니다** · 인쇄 식은 면적 차원인데 Table 2 (0.254 · 0.461 · 0.494 × 10⁻³ · r̄ 0.5 · 1 · 1.5 µm) 는 무차원 → 1/|Ω| 빠진 영역 평균으로 읽힘 (평균 / 최대 국소 0.068–0.071 [카드 산술]) · 흐름 종류 · 경계 · 실현 수 미기재 → 숫자를 τ 표에 넣지 않는다.

> 2026-12-24 추가 — `jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes` [Jeon26Wet] (D.H. Jeon · S. Jang · W. Seon · … · H. Lee · K.T. Lee, Adv. Energy Mater. 2026 e71995 · X 선 CT 구조 + 2 상 LBM 전해액 침투 + 대칭셀 EIS) — 원문 'tortuosity' = 식 (S10) √(ε·D/D_eff) (= 우리 `tau` 꼴) 인데 **값의 정의는 미확정** — 양극 · 구 충전의 크기는 tau2 쪽, 흑연은 √ 쪽에 어울려 하나로 정해지지 않는다 (카드 §3-A) → 확인 전에는 제곱도 인용도 하지 않는다 · **기공 상** (액체 전해질 LIB · SE 상 아님) · 탄소-바인더는 CT 에서 뺌 · 푼 방향 [미확인] · NMC622 압연 3.1 · 2.8 · 2.6 g cm⁻³ 에서 2.64 · 2.12 · 2.07 / 흑연 1.5 · 1.3 · 1.2 g cm⁻³ 에서 1.63 · 1.52 · 1.5 (Table 1 [인쇄]) · ★ 같은 전극의 EIS R_ion 은 순서가 반대다 (AH 9.61 ↔ CH 4.25 · Fig. 6 [판독]) — L·τ/ε 비율로 견주면 양극 셋은 7 % 안에서 맞고 음극은 1.2–2.8 배 어긋난다 [카드 산술] ⇒ 영상 수송값은 EIS 와 **비율**로 먼저 견준다 · 값 전이 0.

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 -->

<!-- ↓↓ 2026-08-19 병합: 다른 워크트리(tmp-litdb-58)에서 온 추가분 ↓↓ -->
- **★ Wang & Wang 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) — 건식 후막의 *두께* 는 주는데 *porosity* 는 안 준다 (Luan 과 같은 병).**
  건식 자립막(NCM94:LPSCl:VGCF:PTFE = 80:18:1:1, 6.5 mAh cm⁻²) 의 **미가압 두께 177.3 µm** 와
  **300 사이클 후 셀 안 두께 127.1 / 131.4 / 138.9 / 128.4 µm** (3.5/3.6/3.7/3.8 V) 를 SEM 으로 준다.
  - ✅ **가정 무관한 유일한 수치 = 두께 감소율 −21.7 … −28.3 %** (두 값 모두 stated SEM).
    ⚠ 단 이것은 **≈500 MPa 성형(우리 DERIVED, 4 t / Ø10 mm 가정) + 300 사이클** 의 **합**이라
    우리 MPM 압밀량과 1:1 대응이 아니다. "건식 자립막은 셀 조립에서 두께의 약 1/4 를 잃는다" 는
    **공정 규모 감각**까지만.
  - ⛔ **porosity·전극밀도·로딩(mg cm⁻²) 전부 미보고.** 우리가 유도하려면 (i) 비용량 200–207 mAh g⁻¹
    (ii) ρ_SE 1.64–2.0 (iii) 사이클후두께≈가압후두께 — **3-가정**이 필요하고 결과가 **ε ≈ 8.6–24.8 %** 로
    벌어진다(4셀 × 가정 폭; 중앙 ~15–18 %). **우리 SBE/DBE 7.9 % 의 앵커로 쓰지 말 것.**
  - ⚠ **사이클 후 두께가 컷오프 전압 순서를 안 따른다**(3.7 V 가 최대 138.9 µm). 산포 6.6 %p 는
    셀-간 편차 ≳ 전압효과 ⇒ 여기서 팽창/수축 추세를 읽으면 안 된다.
  - ★ **DERIVED(ours) SE/solid = 34–38 vol%** (ρ_SE 1.64–2.0) ⇒ **우리 46.7 % 보다 AM-rich**.
    두께는 **127–177 µm vs 우리 72.5 µm (1.8–2.4×)**. ⇒ 같은 계열이되 **더 두껍고 더 AM-rich** =
    수송 제한이 우리보다 강한 침대.
  - ★ **성형/운전 압력 원장 갱신**: 성형 **≈500 MPa**(우리 300), **운전 스택압 200 MPa (Li–In) / 110 MPa (LTO)**.
    ⚠⚠ **이 운전압은 우리 작동압 원장 최상단**이다 — Doux 5 (최적) · Lee2025 2 · Luan 30 · Minnmann 40 MPa.
    즉 **이 셀은 성형압에 가까운 상태로 계속 운전**되어 **저압 void 형성 영역을 아예 안 지난다.**
    본문의 *"100–200 MPa 는 성능에 악영향 없다"* 주장은 **인용 근거가 없다**(⚠ 미검증 주장).

- **★★ Weitze 2024 (`wet_processing_resolved_am_ssb_cathode_manufacturing`, SI 재판독 2026-08-19) — *실제 형상*을 넣고도 압밀 물리가 비어 있는 사례 + 우리가 없는 springback 앵커.**
  ASSB 습식(슬러리→건조→압연) DEM.  **SI 가 접촉 파라미터를 처음으로 열어줬다**(초판 digest 는 본문만 봤다).
  - ★★ **JKR 쌍-유효 영률 E = 135×10⁶ (SI 단위 → 우리 환산 **135 GPa**) 가 AM–AM · AM–SE · **SE–SE 에 똑같이** 걸린다.**
    실물 LPSCl 은 22–24 GPa, 우리 DEM 유효값은 **1.35 GPa** ⇒ **그들 SE 접촉은 실물의 ~6배, 우리 규약의 ~100배 뻣뻣**.
    본문에 **"plastic/plasticity" 가 0회**, 항복 캡 없음, **절대압(MPa) 판독 0회**.
  - ★ **DERIVED(ours)** Hertz 평균접촉압 p̄=(4/3π)E*√(δ/R): E*=135 GPa·R_eff=0.2425 µm 이면 **δ=10 nm 에서 p̄≈11.6 GPa**,
    항복 개시(p̄≈1.1σ_y, 우리 σ_y=0.15 GPa)에 대응하는 겹침은 **δ≈2 pm**.  ⇒ **그들 모델은 LPSCl 이 항복하기
    시작하는 지점조차 표현할 자유도가 없다.**  같은 산술을 우리 E_eff=1.35 GPa 에 하면 항복 개시가 **δ/R_eff≈8.3 %** 이고
    우리 **pure-SE 실측 ⟨δ⟩≈지름의 11 %**(Cronau 대조) ⇒ **δ/R_eff≈0.44 = 항복 개시의 5배** = 확실히 소성 영역
    ⇒ **18× 연화가 접촉을 소성 스케일에 올려놓는 장치**(frame[2]) 재확인.
  - ⚠ **porosity floor 29 % 를 강성으로 귀속하지 말 것.**  같은 SI 가 **CBD 쌍 E = 1–20 kPa**(초연질)로 주고
    그 CBD 가 ~10 vol% 를 차지한다 + **압력 축이 아예 없다**(압연도 0–0.45 만).  ⇒ Varkey(halide E 10.58 → 21/37 %)
    처럼 **E→floor 사다리에 그대로 얹을 수 없다**.  대비는 정성으로만.
  - ★★ **우리가 없는 정량 앵커 = springback.**  DERIVED(ours, 고체부피 보존 + Fig 6 digitized 10점
    0.578/0.559/0.539/0.517/0.492/0.464/0.428/0.390/0.341/**0.291**): 탄성회복 = **압축량의 10–15 %**
    (압연도 0.1 에서 15 % → 0.45 에서 10 %), 압연도 0.45 에서 relaxed 두께 **≈23.8–24.6 µm**(초기 40, 눌림 22)
    — **Fig 5 의 45 % 곡선 종단 ≈24 µm 와 자기일관** ✓.  Sangrós 2019 LIB 점탄성 회복 ~17 % 와 같은 자릿수.
    ⇒ **우리 MPM 제하(unload) 검증 타깃**(우리 DEM=hold, MPM=hold/servo 라 회복을 산출로 안 낸다).
  - ⚠ **압밀곡선 모양이 가속형**(고압연에서 더 가파름) = 실제 분체 압밀의 **감속형(Heckel)과 반대**.
    우리 해석: 소성이 없어 저하중에서 안 눌리고, 고하중에서 roll 이 기하로 밀어넣는 서명.  **Heckel 과 겹치기 금지**(x축이 압력이 아님).

- **★★ Wang & Wang 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) — σ 는 하나도 안 주지만, DRT 가 *우리 접촉망 항을 이름으로 분리*해 준다.**
  - ⛔ **먼저 정직하게 못 주는 것부터**: **복합체 σ_e·σ_ion 실측 0건** (DC 분극·4-probe·블로킹셀·TLM 전부 없음).
    ⇒ **우리 모델 SBE σ_e 73 mS cm⁻¹ (PTFE 미차단) / 54.6 (PTFE 차단) 을 이 논문으로 검증도 반박도 못 한다.**
    현행 앵커 밴드(**Lee 2025 34 @VGCF 3 + PTFE 0.5 · Kim 2024 38.6–65.2**)는 **그대로 유지**.
    **PTFE 함량 스윕도 없다**(1 wt% 한 점) ⇒ **Lee 2025 SI Fig 5 가 여전히 유일한 PTFE↔σ 곡선**이다.
    그들 레시피는 **VGCF 1 wt%(우리·Lee 의 1/3) + PTFE 1 wt%** 라 설령 쟀더라도 우리 값과 직접
    비교가 불가능했을 것이다. ⚠ Lee 곡선을 1 wt% 로 로그보간(≈12 mS cm⁻¹)해 그들 값을 추정하는 것은
    **두 논문을 가로지르는 검증 불가 외삽** — 수치로 쓰지 말 것.
  - ⛔ **집전체 계면저항도 분리 안 됨** (R_s 에 섞임) ⇒ 우리 `R_collector` 12–110 Ω cm² 시나리오와 대조 불가.
    그 축의 정본은 계속 `nam2026_primer_layer_dry_electrode_collector`.
  - ★ **DERIVED(ours) 분리막 σ_ion ≈ 4.3–5.4 mS cm⁻¹** — R_s = 9.4 Ω cm² (1st) · 60 mg 펠릿 · Ø10 mm 다이 ·
    ρ_pellet 1.5–1.9 g cm⁻³ **ASSUMED** ⇒ t ≈ 400–510 µm, σ = t/R_s.
    ⚠⚠ **우리 bulk LPSCl 앵커 사다리에 같은 줄로 올리지 말 것** — 그들 SE 는 **Li₅.₄PS₄.₄Cl₁.₆ (Cl-rich)**
    이고 우리·Cronau(3.0 단결정)·Lee2025(2.19 펠릿)·Minnmann/Kim(1.6)·Bazzoun(1.02)은
    **Li₆PS₅Cl** 이다. **"Cl-rich 계열이 더 빠르다"는 방향 정합**으로만 기록.
  - ★★★ **진짜 소득 = DRT τ-축 귀속 (Table S2, stated)**:
    | 피크 | τ (s) | 그들 귀속 | 우리 대응 |
    |---|---|---|---|
    | **D1** | **10⁻⁶–10⁻⁵** | **양극 입자 간 고체–고체 접촉저항** | ★★ **우리 Kirchhoff/Holm R = 1/(2σ r_c) 접촉망 항 그 자체** |
    | **D2** | 10⁻⁵–10⁻² | 양극 **계면상(interphase)** 내 이온수송 | 우리 STEP3 σ_ion + (우리에겐 없는) CEI |
    | **D3·D4** | 10⁻²–10⁰ | 양극 표면 **전하이동** | 우리 STEP4 Butler–Volmer i₀ |
    **한 사이클(SOC 8+7 점) 동안 D1 은 안정하고 D2·D3·D4 만 움직인다** (Fig 5c·e, stated).
    ⇒ **"정적 접촉망 위에서 σ 를 풀고 열화는 그 위 화학층으로 얹는다"** 는 우리 아키텍처의 실험 지지.
    ⚠ **적용 창은 *한 사이클*이다** — 50 사이클 축(Table S1)에서는 **R_ct2 가 83.8 → 939.7 Ω cm² = ×11.2**.
    "300 사이클 동안 접촉망 불변"으로 확대하면 **틀린다**.
  - ★ **R(N) 3항 실측 (Table S1, 0.1C, 2–3.5 V, 200 MPa)** — 우리 `rint_eis_anchors.csv` 두 번째 앵커 후보:
    | | 1st | 10th | 20th | 30th | 40th | 50th | (ours) × |
    |---|---|---|---|---|---|---|---|
    | R_s | 9.4 | 8.6 | 8.5 | 8.9 | 8.6 | 8.6 | ×0.92 |
    | R_ct1 (Li–In) | 12.5 | 36.1 | 36.5 | 29.4 | 42.7 | **55.4** | **×4.43** |
    | R_ct2 (양극) | 83.8 | 108.0 | 134.1 | 218.7 | 307.1 | **939.7** | **×11.2** |
    (ours) 양극 ASR 분담 **79.3 % → 93.6 %**; 10-사이클 배수 1.29→1.24→1.63→1.40→**3.06** = **가속·초선형**,
    단일 멱함수 불가(국소 지수 0.75 → 1.35). ⚠ 점 6개·오차막대 없음 → **지수는 지시값**.
    ⚠⚠ **논문 본문의 *"R_s·R_ct1 변화 미미"* 는 자기 표와 모순** — R_ct1 은 **4.4×** 다.
    **R_s 만 진짜 안정**. 인용 시 반드시 교정.
  - ★ **자기일관성 교차검증(ours)**: Fig 2d 분극 기저 **≈0.05 V** @0.1C(= 0.65 mA cm⁻², ours 유도) ⇒
    ASR ≈ **77 Ω cm²** — Table S1 1st R_ct2 = 83.8 과 잘 맞는다. ⚠ "분극 과전압"의 정의(η vs ΔV)가
    미공개라 38–77 Ω cm² 로 2× 갈린다 → **인용 금지, 정합 확인용**.
  - ⚠⚠ **GITT D_Li 절대값 인용 금지** — 그들 log D ≈ **−7.4 … −7.9 (cm² s⁻¹)** 는 우리 앵커
    (`docs/ncm_sc_poly_electrochem_anchors.md`: SC 1.5e-15–1e-14 · poly 4e-15–3e-14 m² s⁻¹) 보다
    **100–1000× 크다**. **특성면적 규약 미공개** (ours 가설: 기하 전극면적 사용 → D ∝ S⁻² 과대).
    쓸 수 있는 것은 **"H2→H3 구간에서 D 가 떨어진다"는 같은 셀 안의 상대 추세**뿐.

- **★★ Weitze 2024 — 무차원 σ 를 *형성인자*로 읽으면 우리·Bazzoun 과 한 표에 앉는다 (2026-08-19 재판독의 최대 소득).**
  그들 GeoDict 값은 **이온=SE 벌크, 전자=CBD 벌크를 1.0 으로 정규화**한 것이라 **정의상 F = σ_eff/σ_bulk = φ/τ 인 순수 기하량**이다
  (SE 만 이온 전도 + 선형 문제 ⇒ 그들이 어떤 절대 σ 를 넣었든 F 는 불변).  ⇒ **"무차원이라 비교 불가" 는 반만 맞다.**

  | 출처 | F = σ_eff/σ_bulk | **N_M = 1/F** | 조건 |
  |---|---|---|---|
  | **Weitze 2024** (digitized Fig 8) | **0.0135** | **74** | 압연 45 %, porosity 0.291, φ_SE≈0.18, **압력 미보고** |
  | **Bazzoun 2026 실험** (stated) | **0.134** (=0.137/1.02) | **7.5** | f_CAM 70 wt%, **400 MPa**, full-blocking EIS |
  | **우리 STEP3 SBE** | **0.052 / 0.131 / 0.166** | **19 / 7.6 / 6.0** | vox 0.4/0.3/0.25 µm (**격자 미수렴**, SR-01) |

  - ★★ **그들은 실험의 1/10 이다** — 이 문장만이 규약에 둔감하게 강건하다.  ⚠ 우리 F 는 σ_bulk 기준을 **3.0(단결정)**
    으로 잡은 값이라 Bazzoun 의 **펠릿 1.02** 기준과 규약이 다르다(펠릿 기준이면 우리 F 는 3배) — CLAUDE.md 가
    이미 표시한 **σ_grain 이중계산** 자리다.  우리↔Bazzoun 비교에는 반드시 기준을 붙일 것.
  - ★★★ **원인은 조성이 아니라 연결성이다.**  그들 **SE/solid ≈ 0.18/0.65 = 28 %** 로 **우리 real_14 의 26–27 % 와 거의 같고**,
    φ_SE(전체 기준)도 0.18 vs 우리 0.23 으로 비슷하다.  거의 같은 SE 함량에서 **형성인자만 한 자릿수 낮다**
    ⇒ 차이는 **접촉망 연결성(=압밀 물리)**.  우리 압밀 물리 우위의 **가장 깔끔한 정량 근거**.
  - ★★ **DERIVED(ours) τ_SE = φ_SE/F**: 압연 5 % 에서 **≈375**, 45 % 에서 **≈13** (Bazzoun 실험 ≈4.0; Bruggeman τ=φ^-0.5
    는 φ=0.18 에서 2.4 → F_B=0.076 ⇒ 그들은 유효매질보다 **5.6배**, 저압연에서는 **145배** 나쁘다).
    **φ_SE≈0.15–0.18 은 문헌 이온-percolation 문턱 φ_SE≳25 %(Bielefeld 2019, Famprikis 리뷰 경유) 아래**
    ⇒ 그들의 "압연하면 σ_ion 34배" 는 **문턱을 향해 기어오르는 곡선**이지 문턱 위 운전 영역의 치밀화 응답이 아니다.
    ★ 이것은 우리 **G4 가드**(Stage 22.5 를 φ_AM<0.3 에서 외삽 금지 — 멱함수는 문턱 붕괴를 못 그린다)와
    **같은 물리를 다른 상에서** 본 사례다. 문헌 근거로 인용 가치.
  - ⛔ **전자 축은 밴드에 못 앉힌다**: σ_e = 1.13×10⁻³ × σ_CBD,bulk 인데 **σ_CBD,bulk 가 논문·SI 어디에도 없다(n/a)**.
    역산하면 우리 밴드(Lee 34 · Kim 38.6–65.2 · 우리 SBE **73** PTFE 미차단 / **54.6** 차단)에 앉으려면
    **σ_CBD ≈ 30–65 S/cm** 여야 하고 그 값 자체는 우리 탄소 규약(100 S/cm, CL-47 분말 83)과 같은 자릿수지만,
    **가정 위의 숫자다** ⇒ 원고에 "그들 σ_e 는 우리 밴드 안" 이라고 **쓰지 말 것**.
  - ⚠ **방법 수준 vs 결과 수준을 섞지 말 것** (초판 digest 의 정정): 접촉·계면 저항 항이 없다는 것은 *방법* 상한 논거이고,
    *결과* 는 실험보다 10배 낮다.  게다가 **GeoDict voxel 크기를 보고하지 않아** 목(neck) 기하가 감사 불가다 —
    우리 자신이 CL-25 로 그 노브가 σ 를 크게 흔든다는 것을 **실측**했다는 점이 진짜 방법론적 우위.

- **★★★ Wang & Wang 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) — 이 축에 세 가지를 준다: 실측 복합막 E · in-situ 압력 · "SEM 아래의 파손".**

  **(C-1) ★★ AFM 로 잰 건식 복합막 Young's modulus = 1.263 / 2.248 / 3.056 GPa (Fig S3, stated)**
  논문이 *"good local mechanical integrity"* 한 줄로 흘려보낸 값인데, 우리에겐 **frame[2] 서사의
  첫 같은-공정 실측 밴드**다. E 사다리가 이렇게 채워진다:
  **LPSCl 결정 22–24 (우리 relaxed-ion E_VRH 22.06 · Bazzoun 22.1) → thiophosphate 유리 실측 ≈20 →
  건식 *복합 다공막* 실측 1.3–3.1 GPa** ⇒ **형태만으로 한 자릿수 하락.**
  우리 **E_eff 1.35 (DEM) / 1.53 (MPM champion)** 이 그 밴드 안에 놓인다.
  ⚠⚠ **같은 물리량이 아니다 — 이 구분을 카드·원고·발표에서 반드시 유지할 것**:
  | | 우리 E_eff | 그들 AFM E |
  |---|---|---|
  | 대상 | **SE 입자 하나의 접촉/구성 강성** | **복합막 표면의 압입 응답** |
  | 포함 | granular 재배열·GB slide·micro-fracture 를 **럼핑** | NCM+SE+PTFE+**공극** 국소 혼합 |
  | 방법 | 실험 porosity 에 맞춘 역산 | 힘–거리 + **미공개 접촉모델** |
  | 산포 | — | **3점에 2.4×** |
  ⛔ **금지 문장**: "우리 1.35 GPa 가 실측 2.19 GPa 와 일치한다."
  ✅ **허용 문장**: "건식 황화물 복합막의 µm-스케일 유효 모듈러스는 **실측으로 1.3–3.1 GPa** 이며
  LPSCl 단결정보다 **한 자릿수 낮다**. 우리 연화 E_eff 는 물성이 아니라 프록시지만 **그 프록시가
  놓인 자리는 실측 가능한 복합막 강성 밴드 안**이다." ⇒ *"18× 연화가 자의적"* 비판에 대한 **최선의 방어선**.

  **(C-2) ★★ in-situ 스택압 궤적 — SC 양극은 충전에 *수축*한다 (Fig 6, 110 MPa, LTO zero-strain 대극)**
  | 양 | 값 | 출처 |
  |---|---|---|
  | 충전 중 급강하 | **≈ 2 MPa** | stated |
  | 시작 → 충전1 최소 | **107.60 → 105.65 MPa (−1.95, 1.81 %)** | digitized |
  | 방전1 후 회복 | ≈106.45–106.6 (**미복귀**) | digitized |
  | 충전2 최소 | **105.35 MPa** | digitized |
  | **바닥 래칫** | **−0.30 MPa / cycle** | ours |
  | 2 사이클 누적 비가역 | **1.29 MPa = 1.20 %** | ours |
  | 가역 진폭 축소 | 1.95 → 1.37 MPa | ours |
  ★ **부호가 우리 A10 `cycle_contact_ledger.py --poly-mode` 분기를 지지한다**:
  이 양극은 **SC(단결정) 단독** NCM94 이고 **충전 = 압력 감소 = 수축** 이다 ⇒ **SC = 수축 → 계면 debond**
  (Parks 의 poly **+19 % 팽창**과 부호 반대 = 우리가 `expand-void`/`shrink-proxy` 를 갈라 놓은 근거 정합).
  ⚠ **유보 3**: ① **스택 강성 미공개 → ΔP 를 Δ부피로 못 옮긴다** ("2 MPa = X % 수축" 금지)
  ② 조립압 110 → 측정 시작 **107.6 = 이미 2.4 MPa 완화**돼 있고, 초기 12 h 의 완만한 하강은
  **점탄성 크리프와 구별되지 않는다**(휴지-only 대조군 없음) — 그들이 이를 "가역 구조변화"라 귀속한 것은 미검증
  ③ LTO 의 zero-strain 성도 이 논문에서 확인하지 않았다(문헌 상식 가정).

  **(C-3) ★★ "SEM 은 멀쩡한데 압력은 안 돌아오고 저항은 11배" = 우리 CZM 의 존재 증명**
  같은 셀에서 사후 SEM(Fig S9–S16)은 **박리·크랙·구조손상 없음**이라 하고, in-situ 압력은
  **1.20 % 비가역 손실**, EIS 는 **R_ct2 83.8 → 939.7 Ω cm²** 를 준다.
  ⇒ **파손이 SEM 조사 해상도 아래에 있다.** 우리 접촉원장/CZM(Bucci G_c 2.8±1.8 J m⁻²)이 다루는
  스케일이 정확히 거기이고, 이 논문은 그 스케일의 존재를 **세 독립 관측의 불일치로** 증명한다.
  ⚠ 그러나 그들은 **G_c·K_IC·균열밀도를 하나도 안 쟀다** ⇒ **우리 CZM 파라미터 보정에는 못 쓴다.**
  이것은 *"표적이 실재한다"* 는 증거이지 *"표적의 값"* 이 아니다.

- **★★ Weitze 2024 — *형상까지 넣은* 논문이 "계면이 안 자란다"를 자인한다 + 우리 coverage 두 밴드의 외부 대조점.**
  - **자인 문장(정확히)**: Fig 7 논의 — *"once contact has been established between two or more spheres, no matter how much
    the microstructure is compressed, two phases will not be able to increase their contact area, **since we do not allow for
    much overlap between the different spheres during the calendering stage in the first place**"*; 결론 — *"we were unable to
    observe an increase in interfacial area between different materials on account of their **spherical and rigid** nature …
    considered as a limitation of the model"*; 그리고 σ 논의 — *"**we would expect even higher values for larger interfacial
    areas between materials**"*.  ⇒ **소성 계면성장의 부재가 σ 를 아래로 끌어내린다는 것을 저자가 안다.**
  - ★ **DERIVED(ours) — 그들 AM 표면의 SE 피복률**: Fig 7 digitized 로 A(AM–SE)/[A(AM–SE)+A(AM–CBD)+A(AM–Pore)]
    = 1.08/(1.08+0.72+5.70) = **14.4 %** (압연 5 %) → 1.25/(1.25+0.68+4.05) = **20.9 %** (45 %).
    ⇒ 우리 **Hertz coverage 16–18 %** · **MPM 기하 ground-truth 16 %(gap≤0)** 와 **같은 밴드**,
    우리 **Tabor 소성-확산 coverage 48–52 %** 와는 **다른 밴드**.  ★ "탄성-접촉 피복 vs 소성-확산 피복" 두 밴드를
    가르는 **외부 대조점**이 생겼다 (⚠ 그들 porosity 30–57 % vs 우리 15.6 % — 밀도가 크게 다르다).
  - ⚠ **초판 digest 정정**: AM–SE 는 "거의 일정" 이 아니라 **1.08 → 1.25 (+16 %)** 로 **유일하게 오르는 상-상 계면**이다
    (CBD–SE 1.95→1.82, CBD–AM 0.72→0.68 은 평/하락).  다만 상승분의 대부분은 **AM–Pore 감소의 반사**이지
    접촉면적 성장이 아니다(저자 진단과 일치).
  - ⚠ **논문 자체의 설명 오류 1건(우리 판단)**: 저자는 Fig 7 의 서열(SE–Pore 11.5 ≫ AM–Pore 5.7)을 *"SE has the highest
    volume"* 으로 설명하는데, **자기 Fig 5 가 φ_AM(0.27–0.35) > φ_SE(0.15–0.18)** 을 보여준다.  올바른 이유는
    **비표면적**(S/V=6/d; Ø1.0 SE vs Ø4.5 AM) — φ×6/d 로 계산하면 SE:AM ≈ 2.5 로 관측 2.0 과 정합.
    ⇒ 결과 수치는 무영향, **설명만 틀렸다**.  인용 시 이유를 바꿔 쓸 것.

- **⛔ Wang & Wang 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) — 이 축에 *아무 것도* 주지 않는다 (정직 기록).**
  CAM 이 **NCM94 단결정 2–4 µm 단일 모드**이고 입도·PSD 스윕이 없다. packing 지표(배위수·접촉면적·
  tortuosity·porosity) 전부 미측정. ⇒ **dip·Furnas·bimodal 축 기여 0.** 같은 건식·황화물 계열이라도
  **D 축에서는 인용할 것이 없다**는 것을 명시해 둔다(나중에 "건식 논문이니 여기도 쓰겠지" 하고 찾지 않도록).

- **★ Wang & Wang 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) — 우리가 *그들에게* 해 준 검산 2건 + 우리 가정의 유효창 1건.**
  - ★ **(검산 1) 그들 데이터의 내부 자기일관성**: Fig 2d 분극 기저 **≈0.05 V** (digitized) 를 0.1C
    (= **0.65 mA cm⁻²**, ours 유도) 로 나누면 ASR ≈ **77 Ω cm²** 이고, 이는 Table S1 1st cycle
    **R_ct2 = 83.8 Ω cm²** 와 맞는다. 논문은 두 그림을 연결하지 않는다 — **우리가 이은 것**.
    ⚠ "분극 과전압"의 정의(η vs 히스테리시스 ΔV)가 미공개라 38–77 Ω cm² 로 2× 갈린다 → 정합 확인용.
  - ★ **(검산 2) 양극이 ASR 을 지배한다는 것의 정량화**: Table S1 세 항을 더하면 총 ASR 이
    **105.7 → 1003.7 Ω cm² (×9.5)** 이고 **양극 분담이 79.3 % → 93.6 %** 로 커진다 (ours 유도, 논문 미제시).
    ⇒ 우리 STEP4/R_int 가 *"양극 계면이 지배한다"* 를 **가정**으로 쓰는 것의 **실험 근거**.
    같은 계산이 **논문 본문의 오류도 잡는다** — *"R_ct1 변화 미미"* 는 **4.4×** 로 틀렸고, 안정한 것은 R_s 뿐이다.
  - ★ **(유효창) 정적 접촉망 가정의 실험적 경계**: DRT D1(= 우리 Holm 접촉망 항)이 **한 사이클 내내 안정**
    하다는 관측은, 우리 네트워크 솔버가 **정적 구조 위에서 σ 를 푸는 것**의 **유효 시간창을 실험으로 그어 준다**
    ("SOC 스윕 안에서는 접촉망을 고정해도 된다"). ⚠ 그 창은 **50 사이클 축에서 깨진다**(R_ct2 ×11.2).

- **★ Wang & Wang 2026 (`wang2026_dryprocess_thick_cathode_failure_ncm94`) — 우리 모델에 *없는 축* 5개를 이름으로 드러낸다.**
  1. ★★ **시간구동(캘린더) 열화** — **모든 컷오프에서 0.1C 가 0.5C 보다 빨리 죽는다**
     (3.5 V: 50 cyc 후 **87.1 % vs 98.3 %**; 3.8 V: **77.5 % vs 91.7 %**). (ours) 시간 환산
     0.1C 50 cyc ≈ **1000 h** vs 0.5C ≈ **200 h** (5×) ⇒ 페이드는 1.7–2.7× = **시간과 상관은 분명하나 선형 이하**.
     우리 STEP5/열화·`rint_cycle_traj.py` 는 **전부 사이클 인덱스**이고 **시간 항이 없다.**
     ⇒ **백로그 1순위 후보** (사이클수만으로 열화를 매기면 저율 셀을 낙관 예측한다).
     ⚠ 그들의 두 번째 해석(**고율의 순간응력이 계면을 "self-healing" 재구성**)은 **증거 0의 사변**이다 —
     같은 데이터가 "저율은 시간이 길어 부반응이 더 진행" 하나만으로 설명된다. 채택 금지.
  2. **CEI / 계면상 그 자체** — DRT D2(계면상 내 이온수송)가 커지는데 우리 상(phase) 목록
     (AM · SE · VGCF · PTFE · SDCP · pore) 에는 **계면상이 없다**.
  3. **화학 분해종의 저항 기여** — 사이클 후 XPS 가 **P=O · Li₂S · SO₃²⁻ · SO₄²⁻ · Sₓ²⁻** 를 보이고
     **컷오프가 높을수록 종이 늘어난다**(3.5 V 2종 → 3.8 V 4종, Sₓ²⁻ 는 3.8 V 에서만).
     우리는 이 절연/고저항 상을 **그리지 않는다**. ⚠ 그들도 **정량(원자%·층두께) 은 안 준다** → 상 부피 배정 불가.
  4. **AM 벌크 열화** — **I(003)/I(104) 1.99 → 1.72 / 1.68 / 1.53 / 1.40** (300 cyc, 컷오프 단조).
     우리 AM 은 전기화학적으로 **균질·불변**이다.
  5. **작동압 영역 자체** — 우리 침대는 300 MPa 성형 상태로 **고정**이고 **압력 해제/재가압 경로가 없다**.
     그들은 **200 MPa (Li–In) / 110 MPa (LTO)** 에서 운전하며 **사이클 중 압력이 1.2 % 비가역 감소**한다.
  ⚠ **이 논문으로 못 채우는 우리 축(정직 표기)**: **복합체 σ_e·σ_ion 실측 0** · **PTFE 함량 스윕 0** ·
  **집전체 계면 분리 0** · porosity/로딩/다압력/Heckel 0 · packing·bimodal 0 · G_c/K_IC 0 · 시뮬 0.

- **★ Weitze 2024 (2026-08-19 SI 재판독) — 우리가 *원리적으로* 못 하는 3칸이 다시 확인됐다.**
  - **① 비구형 AM 형상**: LIGGGHTS `multisphere` 로 가능은 하나 production 에 없다.  ⚠ **단 사정거리를 좁혀야 한다** —
    그들의 resolved 는 **AM 한 상뿐**이고, **SE 는 nano-CT 가 SE/CBD/carbon 을 구별 못 해 원리적으로 resolved 불가**
    (저자 명시)라 **단분산 Ø1.0 µm 완전 구**다.  ⇒ ASSB 이온수송의 주역 상에서 그들의 형상 우위는 **적용되지 않는다**.
    우리가 뒤진 칸은 *패킹·기하 사실성*이지 *이온 수송*이 아니다.
  - **② springback / 제하 탄성회복**: 그들은 roll 을 등속 후퇴시켜 회복을 낸다.  우리는 산출로 안 낸다.
    ⇒ **흡수 가치 실재** — 위 §A 의 DERIVED 10–15 % 를 MPM unload 검증 타깃으로.
  - **③ 슬러리·용매·건조 + nano-CT→segmentation→입자추출 자산**: 원천 없음(우리는 건식 지향이라 경로가 다르다).
  - ⚠ **"실험 앵커" 축은 정직하게 동급인 부분이 있다**: 그들의 실험 2점(밀도 1.353±0.001, 건조 porosity 0.53±0.03)은
    **둘 다 보정 타깃으로 소비**돼 held-out 이 0 이고 압연 단계는 앵커가 아예 없다(저자 자인) — 우리가 앞선다.
    그러나 **우리 E_eff=1.35 GPa 도 porosity 보정값**이라 *보정-앵커 축 자체*는 동급이고,
    우리 우위는 **남겨둔 앵커의 수**(Cronau overlap · Bazzoun σ · SEM · Lee/Kim σ_e 밴드 · DEM↔MPM frame[4])에 있다.


---

- **★★ Zhang 2026 (`zhang2026_dryprocess_electrode_architecture_cell_level`, *Nature Energy*) —
  우리 DEM 압밀에 *원리적으로 없는* 자유도 = 전단(shear).  그리고 그들에게도 없는 것 6.**
  ⚠ 액체계 LIB (**FORM/METHOD-ONLY**) — 아래는 전부 *공정 축*의 형태 논의이고 절대값 전이가 아니다.
  - **그들이 하는 것 3단**: ① 실험 = **100 °C · 10 min · 전단응력 1–5 MPa** 건식혼합 → PTFE **피브릴화** →
    VGCF 와 얽힘 ② CGMD = **LAMMPS, Martini-3 유래 LJ 12-6 + 조화 결합/각**, 373.15 K,
    **±x/±y/±z 교대 방향력 ~5 MPa × 12 ns × 30 사이클**, 박스 **1.5³ µm³**, **VGCF 10 사슬(30 비드, R 50 nm)
    + PTFE 500 사슬(70 비드, R 14 nm, L 1,035 nm)** ③ 화학 = 전단이 VGCF 표면 –OH 를 **C=O 로 변태**
    (XPS O1s **533 → 531 eV**; –OH **43.1 → 8.0 %**, C=O **≈0 → 55.3 %**; Raman **I_D/I_G 0.10 → 0.20**).
    결과: RDF 피크 **8.7 → 11.8** (r ≈ 60 nm) · **RoG 60 → 45 nm**(≈ 섬유반경 50) · **섬유간거리 360 → 250 nm**.
  - ★★ **우리에게 없는 것 — 5칸, 정확히**:
    **①** 혼합/전단 단계 자체가 없다 (우리는 **무작위 삽입 → 정착 → 일축 압밀 300 MPa**; 전단 이력 0 스텝).
    **②** 첨가제가 **동역학 객체가 아니다** — VGCF/PTFE/SDCP 는 DEM 입자가 아니라 MPM 복셀에 **사후 seeding**
    (`seed_sdcp` · `seed_sheath` · `--fibre`) ⇒ 그들 것은 움직이고 감기고 끌어당기는데, 우리 것은 찍힌 자리에 영원히 있다.
    **③** **바인더–탄소 결합에너지가 없다** — 우리 PTFE 는 절연 차단상(`sigma_ptfe` 기본 0)이고 VGCF 와 인력 0.
    그들은 **ε(VGCF–PTFE) > ε(PTFE–PTFE)** 로 감김을 만든다.
    **④** **섬유 굽힘·감김 자유도가 없다** — 우리 VGCF 는 **직선 선분 스탬프**(폴리라인).
    **⑤** **온도가 없다** — 우리 DEM 은 **비열적 granular dynamics**, 그들은 373.15 K 서모스탯 MD.
  - ⚠ **그들 전단 모델에도 없는 것 6 (대칭적 정직)**:
    **(a) 박스에 NMC 가 아예 없다** (2성분 VGCF+PTFE 박스) ⇒ 실제 전단이 일어나는 *AM 사이 좁은 틈*의 구속을 안 본다.
    **(b) 압밀/캘린더링이 CGMD 밖**이다 (최종 도전망을 정하는 단계가 모델 밖).
    **(c) 전도도를 안 낸다** ⇒ "전단 → 도전망 → σ_e" 의 마지막 화살표가 **정성**이다.
    **(d) force field 수치가 하나도 없다** (ε·σ·r_c·k_bond·k_angle 전부 미보고) ⇒ **재현 불가**.
    ⚠ 같은 그룹 Alabdali 2023 은 **SI Table S1 로 FF 전문을 공개**했다 — **명백한 퇴보**.
    **(e) 시드·반복·오차막대 0**, 그리고 **Fig 3f 가 수렴하지 않았다**(섬유간거리가 ~660 ns 끝까지 단조 하강, 평탄역 없음)
    ⇒ "~250 nm" 는 평형값이 아니라 **스냅샷**.  (프로토콜 합 **445 ns** vs 그림 x축 **~660 ns** 불일치도 미해소.)
    **(f) 기하가 전극과 어긋난다** (`DERIVED, ours`, 자릿수 논증):
    · **PTFE : VGCF 부피비**가 박스에서 **2.7–3.4 : 1** 인데 실제 전극(탄소:바인더 5:2 질량)은 **0.36 : 1**
      ⇒ **섬유 1개당 바인더가 실제의 약 7.4–9.4배** ⇒ 감김/코팅 정도는 **상한(upper bound)**.
    · **섬유 aspect** — 30 비드 × R 50 nm 를 **1.5 µm 박스**에 넣으면 최대 aspect **≈ 15**, 실물 **>200 의 1/13**.
      (비드가 접하면 길이 3.0 µm > 박스라 **기하 자체가 모순**이거나 섬유가 주기경계를 관통해야 한다.)
      percolation 은 aspect 에 극도로 민감한 양이므로 **이 축소는 결론의 방향까지 바꿀 수 있다**.
  - ⇒ ★★ **원고용 정확한 문장**:
    > *"Dry-processing 문헌은 전단이 도전망을 만든다고 본다 (Zhang 2026, Nat. Energy).  그 축은 우리 DEM 압밀
    > 파이프라인에 원리적으로 없다 — 우리는 전단 이력 없이 일축 압밀만 하고, 탄소·바인더는 동역학 객체가 아니라
    > 사후 seeding 된다.  다만 그 문헌의 전단 모델 자체도 활물질·압밀·전도도를 포함하지 않는 2성분 박스이므로,
    > **현재 어느 모델도 '전단 → 도전망 → σ_e' 를 하나의 사슬로 잇지 못한다.**"*
  - ★ **저비용 흡수 후보 (신규 코드 거의 불필요)**: 우리가 못 하는 것은 *전단 동역학*이지 *전단의 결과*가 아니다.
    **"바인더가 섬유 주변에 편재한다"** 는 결과 상태는 우리 **`seed_sheath`**(A14 SWCNT sheath 배선)로 **이미 표현 가능**하다.
    ⇒ **VGCF 주변 PTFE 편재를 켜고 σ_e 감도를 재는 프로브**가 즉시 가능.
    ⚠ **앵커 없음 → 스윕 전용, 생산 규약 아님 (§F1).**
  - ★ **새로 드러난 우리 공백 2건 (이 논문이 아니었으면 몰랐다)**:
    **① "균일도" 를 진단 지표로 쓰는 것이 부적절할 수 있다** — 이 논문은 **두께방향 CBD 균일도가 같아도
    (오히려 건식이 나쁨: std 1.15 vs 1.00 %) 연결성이 3.6배 다를 수 있다**는 것을 실측했다.
    우리 **A7 graded-z(`--poro-grad`)** 진단은 프로파일 균일성을 본다 ⇒ **"최대 연결성분 분율"이 지표 목록에 빠져 있다.**
    **② 도전재의 *비표면적* 축이 우리 모델에 없다** — 그들 설계원리 2 = *"탄소 비표면적을 최소화해
    탄소–전해질 접촉을 줄인다"*(VGCF **BET 18.6 m² g⁻¹**, MWCNT 200–450 의 1/10~1/24).
    우리 σ_e 모델(STEP3 · Stage 22.5)은 **부피/연결성만** 본다.  ⇒ 우리 백로그 **#30 (carbon–SE 면적 → SE 분해)**
    가 이미 그 자리를 잡아 두었고, **이 논문이 그 훅에 외부 정당화를 준다** (⚠ 소재계는 다름).
  - ★ **셀-레벨 설계대 대조 (DERIVED, ours)**: ρ_NMC 4.8(★ 그들 Sup Table 7 의 Capacity 식이 스스로 쓴 값)·
    ρ_VGCF 2.0 · ρ_PTFE 2.2 · ε = 30 %(그들 목표) 로 환산 ⇒
    **99 wt% · 30 mg cm⁻² 건식막 ≈ 91.4 µm · 3.32 g cm⁻³** (93 wt% 는 **105.0 µm · 3.07**).
    우리 **6 mAh 트랙 111–116 µm** 와 **같은 체급**이다 ⇒ *"우리 후막 트랙은 최전선 LIB 건식 전극과 같은 설계대"*
    라고 **말할 수 있다**.  ⚠ 단 **불활성 비율은 비교 불가**(그들 "불활성"에 SE 가 없다; 우리 SE 18 wt% 는
    불활성이 아니라 **이온 경로**) · **에너지밀도도 비교 불가**(그들은 **material-level 868 Wh kg⁻¹** 만,
    **셀-레벨 Wh kg⁻¹·Wh L⁻¹ 은 0개** — 제목이 "cell level" 인데도).
    셀-레벨 수치는 `luan2025_graded_cathode_400whkg_pouch`(404 Wh kg⁻¹ ASSB 파우치)에서 인용할 것.
  - ★★ **⑩ 2026-08-11 VGCF/PTFE 계획서와의 관계 — 이 논문은 그 계획서의 *원전*이다** (카드가 늦게 만들어졌다).
    정본: `docs/plan_vgcf_ptfe_coupling_20260811.md` + `docs/reviews/codex_review_request_vgcf_ptfe_plan_20260811.md`.
    카드 §14 가 그 계획서의 열린 질문(Q-B1~B3 · Q1~Q5)에 **원문 대조로** 답한다.  요약:
    · **인용값 13행 전부 원문과 일치** ⇒ 계획서의 결정은 **잘못 옮겨 적은 값 때문에 흔들리지 않는다**.
    · **P3(PTFE 매개 VGCF 배치상관) DROP 유지 — 원문이 근거 3개를 더 준다**:
      (6-a) CGMD 박스의 **PTFE:VGCF 가 실제 전극의 7.4–9.4배** ⇒ −31 % 는 **상한**
      (6-b) **Fig 3f 미수렴**(~660 ns 까지 단조 하강, 평탄역 없음) + 프로토콜 합 445 ns ↔ 그림 660 ns **불일치**
            ⇒ 250 nm 는 **평형값이 아니라 스냅샷**
      (6-c) 모델 섬유 **aspect ≈ 15–30** (실물 >200 의 1/13), 그리고 30 비드×R50 nm 는 1.5 µm 박스와 **기하가 모순**
      ⇒ 계획서의 *"방향만 남는다"* 에 **"그 방향조차 바인더 과잉·미수렴·aspect 축소 위에서 잰 것"** 을 덧붙인다.
    · **Q2(VGCF 기본등급) 유지** — ★ 새 논거: **논문 자신의 CGMD 도 AR>200 을 모델하지 않는다**(박스상 AR 15–30)
      ⇒ *"우리 σ_e 폼이 잘못된 형상 위에서 fit 됐다"* 는 **이 논문으로 지지되지 않는다**.  Stage 22.5 동결 유지.
    · **Q4(PTFE §F1 앵커) 확정: 메우지 않는다** — 원문이 두 곳에서 PTFE 를 *"before fibrillation"* /
      *"initial particulate morphology prior to shear-induced fibrillation"* 로 명시.  우리 PTFE_D/L 은 **섬유화 후**.
      그리고 논문은 **섬유화 후 치수를 아무 데도 정량하지 않는다**.
    · **Q5(#30 carbon-SE 면적 유비) 성립하되 형태까지만** — 기전 형태(탄소 표면 전자전달 → 전해질 산화)는 같고
      **반응 상대가 액체 카보네이트 vs 고체 LPSCl 로 달라 속도상수 전이 불가** ⇒ **#30 을 "면적만 계산, 속도는 §F1"**
      로 둔 현재 설계가 옳다.  (⚠ 이 논문은 속도상수를 안 준다; LSV 조차 Al 공식으로 부분 오염.)
    · ⚠ **계획서에 좁혀야 할 표현 2건 (원문 정독으로 발견)**:
      ① 계획서 §1-(d) 가 217× AM-우회비를 우리 per-AM `je` 와 *"같은 부류·같은 이산화"* 라고 썼는데,
         그 COMSOL 메시는 **2D 단면을 z 로 복제한 준-2D 압출체**다 (*"stacking two identical images together"*)
         — 우리 STEP3 는 진짜 3D 복셀이므로 **"같은 이산화" 는 과하다**.
      ② 그 대조의 σ 는 **`zhang2023` 과 같은 상수표**(σ_CBD 700 · σ_NMC 5e-3)라 **독립 앵커가 아니다**
         ⇒ 앵커 CSV 에 **`same-source as zhang2023` 플래그**가 필요하다.
    · ⚠ **τ 2.49/2.87 을 앵커 CSV 에 넣지 말 것** — 규약이 논문 안에서 미끄러진다 (위 ⑨).

> 🎬 **[Kang25] Supporting Movies S1–S3 판독 + 전달물성 조건 복원 — 보강 2026-09-03** `[Kang25-movies]`
> [`papers/kang2025_bollard_anchored_binder_dry_electrode.md`] §3e · §4.10 · §7b · §10.5.
> **축 E(우리가 문헌을 검증하는 자리) + 축 F(아직 못 하는 것) 양쪽에 걸린다.**
>
> **① 축 E — 우리가 이 논문의 그림을 *다른 매체로* 검증했다.**  2판이 `Fig 4f` 곡선을 픽셀 디지타이즈해
> *"PTFE-only 는 4.75→6.60 Å 들뜬 뒤 8–8.5 ps 에 피크"* 로 읽었는데, 이번에 **SI 동영상(337 프레임/10 ps)** 에서
> 저자가 평균에 쓴 바로 그 **진한-파랑 F 부분집합**을 독립 추적하니 최대 들뜸이 **t = 8.48 ps** 로 나왔다.
> **플롯 이미지 ↔ 3D 렌더 = 서로 다른 매체 두 개가 같은 시점**을 준다 ⇒ 2판 디지타이즈 검증 완료.
> 서열도 재현된다: **S1(PTFE-only) 들뜸이 S2(PC_2Na) 의 2.7× · S3(PC_1Na) 의 7.4×**.
> ⚠ 이 재측정은 **2D 투영 중심**이고 **스케일을 2판 디지타이즈에서 차용**했다 ⇒ **시점·서열·배수만 인용**, Å 절대값 신규 인용 금지.
>
> **② 축 E — 논문이 안 적은 측정조건을 역산으로 복원했다.**  `Fig 3b`(R_s) ↔ `Fig 3c`(σ_e) 를 `σ = 1/(R_s·t)` 로 풀면
> 건식 5종이 전부 **t = 99.3 ± 1.4 µm** 로 수렴한다(±2 %).  ⇒ (i) `Fig 3b` 의 양은 **시트저항 Ω/□** 이고
> 인쇄된 *"Resistivity (Ω cm⁻²)"* 는 **이름·단위 둘 다 오기**, (ii) 논문이 *"identical"* 이라고만 한 두께가 **≈100 µm**
> (Table S4 양극 100 µm 와 독립 일치), (iii) σ_e 는 **R_s 의 자기일관 유도량** ⇒ **값 자체는 신뢰 가능**.
> ⚠ 단 **σ_e 1.30 S/cm 는 `93:5:1:1`(PC:PTFE = 1:1) 전극 값**이고 production `PC_PTFE73`(0.6 PTFE/1.4 PC) 이 **아니다** —
> 논문은 73 조성의 σ_e 를 재지 않았다.  **73 의 σ_e 로 인용 금지.**
>
> **③ 축 F — 접촉저항(CL-38) 의 제3자 근거는 여기 없다.**  우리는 *"복셀 솔버가 접촉저항 0 → σ_e 가 실측 TLM 대비 ~440×"*
> (CL-38) 의 외부 근거를 찾고 있는데, 이 논문에는 **`contact resistance` 라는 말 자체가 0회**다.
> 가장 가까운 값 = 반쪽셀 EIS 반원 *"interfacial resistance"* **39.01 Ω**(PC_PTFE73) vs **68.65 Ω**(PTFE) @10 cyc.
> ⛔ **쓸 수 없다** — 세 층위가 어긋난다: **양**(R_ct 전하이동 ≠ 입자접촉 협착저항) · **계**(액체전해질 LIB ≠ 황화물 ASSB) ·
> **분해**(TLM 처럼 전자/이온/접촉을 나누지 않은 단일 반원).  ⇒ **CL-38 은 계속 TLM 문헌으로만 앵커한다.**
>
> **④ 축 A — 압밀 규약이 우리 `hold` 의 산업판이다 (양날).**  이 논문은 **성형압 수치가 문서 전체에 0건**
> (`MPa/kPa/bar/psi/ton/kgf` 전수 검색 = 0)이고, 압밀을 **밀도로 정지**시킨다 — 열간 롤(하부 145 °C / 상부 130 °C,
> feed 120 cm/min)을 **3.0 g/cm³ 에 닿을 때까지 반복 통과**.  ⭕ **우리 MPM `--protocol hold` 가 인위적 선택이 아님**을
> 보이는 문헌 근거.  ⚠ **그러나 상호검증이 아니라 공통 취약점이다** — 플래튼 정본이 확정했듯 `hold` 에서
> **porosity 는 정지 프레임의 함수**이고, 이 논문의 porosity 도 *측정이 아니라 밀도·tap density 에서 역산한 계산값*
> (§6.3, 재계산 시 +2.2 %p 어긋남)이다.  **양쪽 다 "정지규약이 값을 정한다"** 에 걸려 있다.
>
> **⑤ 축 B — "다공성이 σ_e 를 올린다" 는 우리 폼과 부호가 반대다.**  본문 결론문이
> *"high electrical conductivity **due to its higher porosity** and lower tortuosity"* 라고 적는다.
> 우리 Stage 22.5 σ_e 폼은 **`φ_AM⁴`** 를 쓰고, 그 지수 4 는 n=76 코퍼스에서 **정확히** 선택됐다
> (3.5 → ΔLOOCV −0.007 / 4.5 → −0.027).  ⇒ 공극↑ = φ_AM↓ = σ_e **4제곱 급감**.
> ★ **논문 자신이 앞 문단에서는 옳게 쓴다** — σ_e 상승을 *"uniform distribution … 3D network … increases the
> **direct contact area**"* 로 귀속한다(= 우리 `√A_AM-AM` 항과 같은 물리).  결론문에서 근거를 갈아탄 것이 오류다.
> ⇒ **인용은 "분산·접촉면적 개선" 쪽만**; *"다공성이 전자전도를 개선"* 은 인용하지 않는다.
> (⚠ **이온 쪽은 이 논문이 맞다** — LIB 액체전해질은 기공이 전도체다.  그 위상 역전을 우리 ASSB 로 옮기면 안 된다.)
>
> **⑥ 인용 금지 하나 추가** — `Fig S1` 모식도의 장점 퍼센트 7개(**+45 % 용량 · −19 % 제조비 · −38 % 에너지비 ·
> −90 % 임피던스 · +96 % 접착 · −2 % 재료비 · −14 % 설비비**)는 **출처 표기가 없고 이 논문의 실측과도 안 맞는다**:
> 접착 실측은 0.5733→0.9615 N/cm = **+67.7 %**(≠ +96), 임피던스는 68.65→39.01 Ω = **−43.2 %**(≠ −90).
> ⛔ **Fig S1 의 어떤 퍼센트도 이 논문 근거로 인용 금지** (건식-vs-습식 프레이밍에 쓰기 딱 좋아 보여서 특히 위험하다).
>
> **⑦ 우리 축의 음성 결과 (이 논문에 *없다*)**: 접촉저항 0 · 성형압 0 · **탄소 퍼콜레이션 문턱 0**
> (Super P **5 wt% 고정**, 스윕 없음 — `percolation` 이라는 말이 전문에 없다) · σ_e 의 온도·압력 조건 미기록 ·
> 기계물성은 **필름 MPa 스케일만**(PTFE 3.50 / PC_PTFE 0.15 MPa) 이라 우리 MPM 입력(PTFE 1.8 GPa)과 **~500× 층위 차** ⇒ 서열만.
