<!-- digest 초판 2026-12-21 (litdb-curator · N-187 · 듀엣 세션 A4).
     ① PDF = 정식본 본문 8 pp `litdb/inbox/solovykh2026_A4_main.pdf` (1저자 업로드 이름 "1-s2.0-S0010465525004035-main.pdf" · sha256 e68e346a8427df040b70e97b062cefed4c2b16ba9384da4369b350355b136218)
        + 대조용 프리프린트 arXiv:2505.14245v1 (9 pp · `litdb/inbox/solovykh2025_A4_preprint_arxiv.pdf` · 업로드 이름 "A4. Preprint Path-integral molecular dynamics with …pdf" · sha256 0ce26db431331c003440f7800b1d7090701809c62bfa498e64725994a41dea75)
        + 1저자 메모 "A4. 출처와 자료 상태.txt" ("arXiv PDF 확보. 별도 부속자료 확인되지 않음").
        정식본 PDF 쪽 = 인쇄 쪽 (p1–p8 · 쪽 아래 번호 1:1 확인). 카드의 쪽 번호는 모두 정식본 쪽이다 (프리프린트 쪽은 'pre p…' 로 따로 적음).
     ② 크롭 44 장 = 그림 6 (도구) + 표 1 (도구가 쪽 전체를 삼켜 손으로 다시 자름) + 식 14 (eq_1–eq_14 손 크롭 · eq_6–9 는 윗줄 조각 때문에 두 번 다시 자름)
        + 알고리즘 1 + 근거 문단 19 (txt_* · x01 · x02 · x13 · x17 · x18 은 이웃 줄 조각 · 끝 줄 잘림 때문에 다시 자름) + 프리프린트 대조 3 (fig_2_preprint · tab_1_preprint · fig_6_preprint · 두 장 다시 자름).
        전부 열어 봄 (쌓은 접촉 그림 9 장 + 다시 자른 것 개별).
     ③ [판독] 방법: `Fig. 3` · `Fig. 5` · `Fig. 6` 은 matplotlib 벡터 그림이라 PDF 경로 좌표를 뽑아 눈금 (축마다 6–9 개) 에 선형 맞춤해 읽음 (맞춤 잔차 < 0.02 단위 · 마커 중심) — 그다음 렌더 그림 눈 판독으로 한 번 더 확인 (두 번 읽음). `Fig. 4` 봉우리 높이는 P = 1 과 P = P₅₀ 만 벡터로 읽고 눈 판독과 맞춰 봄 (중간 P 곡선은 경로가 쪼개져 벡터 값이 눈 판독과 안 맞아 쓰지 않음). `Fig. 2` 포논 최대 진동수는 래스터 그림 눈 판독.
     ④ SI 확인: 본문 · 프리프린트에 'Supplementary' · 'Supporting' · 'Fig. S' · 'Table S' · 'Appendix' 0 건 → 빠진 SI 없음. 자료 = 튜토리얼 저장소 [56] (GitLab · 링크는 카드에 옮기지 않음 · 열어 보지 않음).
     ⑤ 1저자 요청 (12-18): "dft, dem 잘 분류해서 써줭" · "sup 같은거 누락됐다 싶으면 얘기해줘" → 계산 전부 DFT · MLIP 트랙 (§3–§10) · DEM 트랙은 §11 한 절 (내용 0 이라는 판정과 그 이유) · SI 누락 없음 (위 ④).
     ⑥ 값 규율 (프로토콜 §6): 문헌 값은 소환값 — 우리 db 절대값과 섞지 않는다 · 우리 쪽은 위치 (파일 · 절) 만 적는다.
     ⑦ 공유 표: 정독 출력 `_curation/reading/batch_226` · `comparison_vs_ours.md` Ref key [Solov26PIMD] + §J-123 · INDEX.md 🤖 MLIP 방법론 절 (shapeev2016 다음) · INDEX_DEM 행 없음 (DEM 0) · pdf_map · _sources 이 카드 항목만. -->

# Path-integral molecular dynamics with actively-trained and universal machine learning force fields — Solovykh, Rybin, Novikov & Shapeev (*Comput. Phys. Commun.* 319, 109902 (2026))

> slug `solovykh2026_mtp_pimd_ipi_active_learning_nqe_lih_si_thermal_expansion` · DOI `10.1016/j.cpc.2025.109902` · type `MLIP 방법 (MTP · MLIP-2) × 경로적분 MD (i-PI) · 능동 학습 (maxvol γ) · 핵양자효과 (NQE) · 대조 = 범용 MLIP MatterSim-v1.0.0-1M · QHA-DFT (phonopy) · 실험 (인용) · 계 = LiH (216 원자) · Si (64 원자) · DFT = VASP PAW PBE · 실험 0` · PDF 정식본 8 pp (그림 6 · 표 1 · 식 14 · 알고리즘 1) · SI 없음 · 프리프린트 arXiv:2505.14245v1 대조 (§19) · digested `2026-12-21` · status ✅ · 태그 **[외부 · 방법 · MLIP × PIMD · LiH · Si (argyrodite 아님) · 열팽창 · DFT/MLIP 트랙 주 · DEM 0]**

> elements: Li, H, Si
> methods: DFT, AIMD, MD, MLIP, phonon, PIMD, active learning, QHA, RDF
> 🔗 **관련**: `shapeev2016_moment_tensor_potentials` (MTP 원전 · 이 논문 ref [17] · 같은 교신 그룹) · `kim2024_mtp_argyrodite_disorder_gb` (argyrodite 에 MTP + 능동 학습 · γ_select 5 / γ_break 20 — 이 논문 γ_th 2.1 / γ_cr 10 과 §7b 에서 대조) · `lai2025_haml_li_metal_lpscl_interface_doping_seFO` (MTP 재학습 판정 γ ≥ 10 / 20) · `petmad2026_lightweight_universal_interatomic_potential_mad` (범용 MLIP 로 i-PI PIMD 를 돌린 다른 예 · 액체 물) · `wilson2022_batch_active_learning_interatomic_potentials` (배치 능동 학습) · `uma2026_family_of_universal_models_for_atoms` (우리 엔진 — 이 논문의 MatterSim 자리) · `imbalzano2021_committee_uq_md_thermodynamic_averages` (i-PI · 불확실도 · 같은 Ceriotti 계열 도구) · `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` (Li₆PS₅Cl 열팽창을 **고전** DPMD NpT 100–1200 K 로 뽑은 카드 — 이 논문이 보인 '고전 MD 의 저온 열팽창 과대 · 영점 팽창 누락' 이 바로 걸리는 자리 · §7a · Q2). · (2026-12-21 전수조사) `ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning` (같은 MTP · 능동 학습 · Li₆PS₅Cl · §J-126).

> **저자**: **A. A. Solovykh\*** (모스크바대 물리학부 · Skobeltsyn 핵물리연구소 · Skoltech) · **N. E. Rybin** (Skoltech · Digital Materials LLC) · **I. S. Novikov** (HSE · Skoltech · MIPT · Emanuel 생화학물리연구소) · **A. V. Shapeev** (Skoltech · Digital Materials LLC). 교신 Solovykh. 기여 (p7): Solovykh = 원고 · 시각화 · 방법 · 조사 · 분석 · 자료 · 착상 / Rybin · Novikov = 검증 · 지도 · 소프트웨어 / Shapeev = 검증 · 지도 · 소프트웨어 · 과제 관리. 편집자 Andrew Hazel. 연구비 러시아과학재단 23-13-00332.
>
> **서지 (정식본 p1 표지 대조 — 1저자 메모 · 상태 줄 서지와 차이 없음)**: *Computer Physics Communications* **319** (2026) 109902 · 접수 2025-06-03 · 수정 2025-09-19 · 수리 2025-10-13 · 온라인 2025-10-16 · © Elsevier (권리 유보). 분야 표지 'Computational Physics'. 참고문헌 64 (프리프린트 62). 그림 6 · 표 1.
>
> **구성**: 서론 (p1–p2) → 방법: 2.1 PIMD (식 1–4) → 2.2 MTP (식 5–9) → 2.3 외삽 등급 · 능동 학습 (식 10–12 · Algorithm 1) → 2.4 MLIP-2–i-PI 인터페이스 (`Fig. 1`) → 2.5 계산 세부 (LiH · Si · 검증 `Fig. 2` · `Table 1`) → 3.1 양자 극한 수렴 (`Fig. 3` · `Fig. 4` · 식 13) → 3.2 LiH 열팽창 (식 14 · `Fig. 5`) → 3.3 Si 열팽창 (`Fig. 6`) → 4 결론 (비용) → 자료 공개 (튜토리얼).
>
> **본 digest 에서 실제로 본 그림**: 6 장 전부 (`Fig. 1`–`Fig. 6`) + `Table 1` + Algorithm 1 + 식 14 + 근거 문단 19 + 프리프린트 `Fig. 2` · `Table 1` · `Fig. 6`. 본문 서술과 어긋난 그림: `Fig. 3` (0 K 점 없음 · 값 3 mÅ 차) · `Fig. 6` (Okada 곡선 범위 · '(Fig. 6)' 인용 대상) — §10.

---

## 0. 이 digest 를 읽는 법 — DFT 트랙 / DEM 트랙 나눔 (먼저)

| 부분 | 어느 트랙 | 절 |
|---|---|---|
| MTP 함수꼴 · 학습 손실 · maxvol 외삽 등급 γ · 능동 학습 반복 | **DFT · MLIP** (방법) | §4b · §4c · §8 |
| i-PI 서버–클라이언트 (소켓) 로 MLIP 를 PIMD 에 붙이는 법 | **DFT · MLIP** (도구) | §4d |
| 비드 수 규칙 P ∼ ħω_max/k_BT (×1.7) 와 LiH 수렴 시험 | **DFT · MLIP** (NQE 규약) | §3b · §5.2 |
| LiH · Si 격자상수 a(T) · 선열팽창 α_L(T) · RDF — 고전 MD 대 PIMD 대 QHA 대 실험 | **DFT · MLIP** (열물성 검증) | §3c · §3d · §5.3 · §5.4 |
| MTP 대 범용 MLIP (MatterSim) 대조 | **DFT · MLIP** (우리 UMA 자리) | §7a |
| 입자 · 접촉 · 압력 · 기공 · 가공 | **DEM** — **내용 0** | §11 (이유만) |

**한 줄 판정**: 순수 원자 규모 방법 논문이다 (LiH · Si). DEM 으로 넘길 입력값은 없다. 우리에게 닿는 곳은 ① MLIP 를 고를 · 학습할 때의 **능동 학습 문턱과 검증 규약** ② 우리 MLIP-MD 가 **고전 (P = 1)** 이라는 점이 격자상수 · 열팽창에 주는 **계통 오차의 크기 감각** (Li 를 가진 가벼운 계에서) ③ 범용 MLIP 가 열팽창 같은 2 차 미분량에서 어느 정도 맞는지의 한 사례 — 세 군데다.

---

## 1. 한 줄 요약

MLIP-2 의 MTP 를 i-PI 의 클라이언트로 붙이는 인터페이스를 만들어 **PIMD 도중에 능동 학습** (γ_th 2.1 · γ_cr 10) 을 돌리고, 그 MTP 와 범용 MLIP MatterSim 으로 LiH · Si 의 열팽창을 고전 MD · PIMD · QHA · 실험과 견준다 — LiH 는 NQE 로 저온 격자상수가 ≈2 % (0.094) 커지고 고전 MD 의 α_L 은 ≈64–70 ×10⁻⁶ K⁻¹ 로 거의 평평하게 과대인 반면 MTP-PIMD 는 Jex 실험과 겹치며, Si 의 음의 열팽창 (≈30–110 K) 을 두 MLIP 모두 PIMD 로만 재현한다 · 비용은 Si DFT-PIMD > 10⁸ CPU 시간 ↔ MTP-PIMD ≈ 10⁴ CPU 시간 (AIMD · 능동 학습 포함) [인쇄 · p5–p7].

## 2. 메타

- **계 두 개**: LiH (암염 · 3×3×3 정육면체 초격자 216 원자) · Si (다이아몬드 · 2×2×2 정육면체 초격자 64 원자) [인쇄 · p4]. 둘 다 결함 · 무질서 없음.
- **NQE 를 넣는 법**: PIMD (고리 고분자 · P 비드) — i-PI 가 핵 운동 (서버) · MLIP 가 힘 (클라이언트). 등방 압력조절 0 GPa (NPT) · 0.5 fs · 온도마다 30 ps (뒤 25 ps 평균) [인쇄 · p4].
- **MLIP 둘**: ① MTP (MLIP-2 · 이 논문이 학습 · 능동 학습) ② MatterSim-v1.0.0-1M (범용 · 'out-of-the-box' · 미니판 · ASE–i-PI 연결) [인쇄 · p4].
- **대조 둘**: QHA-DFT (phonopy · 설정 미기재) · 실험 (LiH = Jex 1974 [62] · Si = Okada & Tokumaru [51] · Middelmann [53] · Batchelder [54]) [인쇄 · p6 캡션].
- **실험**: 0 (모든 실험값은 인용).
- **SI**: 없음. 자료 공개 = 튜토리얼 저장소 [56] (LiH 능동 학습 · RDF · Si LTE 예제) [인쇄 · p7].

## 3. 핵심 수치

> 표지: [인쇄] = 본문 · 표에 숫자로 있음 · [판독] = 그림에서 읽음 (PDF 벡터 좌표 → 눈금 맞춤 · 눈 판독으로 두 번째 확인 · 머리 주석 ③) · [카드 산술] = 이 카드가 계산 (식을 같이 적음) · [미확인] = 논문이 말하지 않음.

### 3a. 학습 집합 · 검증 (`Table 1` · `Fig. 2` · p4)

| 항목 | LiH | Si | 표지 · 위치 |
|---|---|---|---|
| 초격자 · 원자 | 3×3×3 · 216 | 2×2×2 · 64 | [인쇄] p4 |
| AIMD (첫 자료) | 2 ps · 1 fs · 2000 구조 · 300 eV · Γ 만 | "LiH 와 비슷" | [인쇄] p3–p4 · 온도 · 앙상블 [미확인] |
| 단일점 DFT | 650 eV · k 2×2×2 | 500 eV · k 4×4×4 | [인쇄] p4 |
| MTP 수준 · 매개변수 | 16 · 222 | 24 · 913 | [인쇄] p4 |
| R_min · R_cut | 1.42 · 5 (정식본 단위 없음 · 프리프린트 Å) | 2 · 5 | [인쇄] p4 · pre p4 |
| 첫 학습 집합 (비상관 40 + maxvol) | 203 | 115 | [인쇄] |
| 능동 학습 ① 고전 MD (P = 1 · NVT 500 K · 0.5 fs) | +50 | +235 | [인쇄] |
| ħω_max | ≈ 0.142 eV | ≈ 0.063 eV | [인쇄] p4 · `Fig. 2` 포논 최대 ≈34 THz (= 141 meV) · ≈15.1 THz (= 62 meV) [판독 · 카드 산술 1 THz = 4.136 meV] |
| 능동 학습 ② PIMD (NVT 100 K) | P = 30 · +60 | P = 16 · +13 | [인쇄] |
| 최종 학습 집합 | **313** | **363** | [인쇄] (203 + 50 + 60 = 313 · 115 + 235 + 13 = 363 ✓ [카드 산술]) |
| 훈련 RMSE 에너지 · 힘 · 응력 | **0.26 meV/atom · 14.81 meV/Å · 61.75 MPa** | **0.55 meV/atom · 34.94 meV/Å · 71.61 MPa** | [인쇄] `Table 1` · `Fig. 2` 같은 값 · ⚠ 프리프린트 14.12 · 0.54 · 33.40 (§19) |
| PCC 에너지 · 힘 | 0.99995 · 0.99853 | 0.99998 · 0.99924 | [인쇄] `Fig. 2` 그림 안 글자 (정식본에만) |
| 학습 가중치 w_e · w_f · w_s | 1.0 · 0.01 · 0.001 (기본값) | 같음 | [인쇄] p4 |
| γ_th · γ_cr | 2.1 · 10 | 같음 | [인쇄] p3 ([18] · [38] 에서) |

⚠ **검증은 전부 학습 집합 위**: 'Train RMSE' 만 있고 따로 떼어 둔 시험 집합 · 교차 검증이 없다 [인쇄 · p4 x09 근거 문단 · `Table 1` 열 이름]. `Fig. 2` 산점도도 "structures from the training set" [인쇄 · 캡션].

### 3b. 비드 수 수렴 — LiH a(T) (`Fig. 3` · p4–p5)

| 서술 · 값 | 값 | 표지 |
|---|---|---|
| 최저 온도 점 | **10 K** (점 온도 10 · 25 · 50 · 75 · 100 · 125 · 150 · 200 … 550 K) | [판독] — 0 K 점은 그림에 없음 |
| 본문 '0 K' 격자상수 | P = 1: **3.990** · P = P₀: **4.084** · 차 **0.094 (≈2 %)** (정식본 단위 없음 · 프리프린트 Å) | [인쇄] p5 |
| 그림 10 K 점 | P = 1: **3.993** · P_T: **4.087** · 차 **0.094** Å | [판독] — 본문 값과 둘 다 +3 mÅ 어긋남 · 차는 같음 (§10 ④) |
| 550 K 에서 남는 NQE | P = 1 4.131 · P_T 4.153 → **0.023 Å (0.55 %)** | [판독] · [카드 산술] — NQE 가 '줄어든다' 는 맞지만 550 K 에서도 0 이 아님 |
| '100 K 부터 16 비드 충분' | P = 16 4.083 ↔ P_T 4.088 (−5.0 mÅ) — NQE 이동 (P_T − P₁ = 0.071 Å) 의 **93 %** | [판독] · [카드 산술] |
| '200 K 8 비드 충분' | P = 8 4.090 ↔ P_T 4.095 (−4.9 mÅ) — 이동 0.051 의 **90 %** | [판독] · [카드 산술] |
| '400 K 4 비드 충분' | P = 4 4.119 ↔ P_T 4.123 (−4.6 mÅ) — 이동 0.030 의 **85 %** | [판독] · [카드 산술] |
| 식 (4) 값 (100 · 200 · 400 K) | **16.6 · 8.3 · 4.1** | [인쇄] p5 · ħω_max 0.142 eV 로 다시 세면 16.5 · 8.2 · 4.1 [카드 산술 0.142/(8.617×10⁻⁵ T)] |
| P_T 정의 | `Fig. 3` 캡션 **P = 1.7·ħω_max/k_BT** ↔ 결론 p7 **P = P_T = ħω_max/k_BT** (1.7 없음) | [인쇄] — §10 ③ |
| P_T at 50 K | 56 (`Fig. 4` 범례 'P = P₅₀ = 56') = 1.7 × 0.142/(k_B·50 K) = 56.0 ✓ | [인쇄] · [카드 산술] |
| P_T at 10 K (그림 최저 점) | ≈ 280 비드 → 216 × 280 ≈ 6.0 × 10⁴ 원자-복제 | [카드 산술] — 논문은 비드 수 · 비용을 온도별로 안 적음 [미확인] |

### 3c. LiH 선열팽창 α_L (`Fig. 5` · p6) — 단위 10⁻⁶ K⁻¹

| T | MTP 고전 MD | MTP-PIMD | MS 고전 MD | MS-PIMD | QHA | Jex 실험 [62] |
|---|---|---|---|---|---|---|
| 25 K | 66.5 | 0.56 | 68.8 | 0.85 | (20 K) 0.10 | ≈0.24 |
| 100 K | 70.1 | 8.9 | 67.8 | 9.3 | 11.0 | ≈7.3 |
| 200 K | 66.8 | 24.9 | 67.2 | 30.6 | 28.4 | ≈22.7 |
| 300 K | 64.4 | **35.2** | 67.5 | 39.3 | 41.7 | **≈35.4** |
| 400 K | 64.1 | 44.7 | 68.7 | 48.5 | 52.4 | ≈43.7 |
| 500 K | 66.3 | 51.5 | 71.2 | 56.4 | 61.7 | ≈49.6 |
| 550 K | 68.1 | 54.9 | — | — | (560 K) 66.9 | ≈51.7 |

전부 [판독] (마커 중심 · 실험은 점선 경로를 선형 보간). 읽는 법:
- 고전 MD 는 두 MLIP 모두 64–71 로 **거의 평평** — PIMD 와 300 K 에서도 ≈ 1.8 배 [카드 산술 64.4/35.2]. 본문: "approximately constant and significantly higher … up to 500 K and more" [인쇄 p6].
- MTP-PIMD 는 300 K 에서 실험과 0.5 % 안 · 550 K 에서 +6 % [카드 산술]. MS-PIMD 는 200 K +35 % · 300 K +11 % [카드 산술] ("slightly overestimated" [인쇄]).
- QHA 는 ≈150 K 부터 실험보다 큼 (150 K 20.4 대 ≈15.3 [판독]) — 본문 "already at temperatures of about 150 K … overestimates" [인쇄 p6] 와 맞음. 두 패널의 QHA 곡선은 점마다 같음 (같은 QHA-DFT) [판독].
- MTP 고전 MD 곡선은 75–100 K 에 70.4 의 봉우리 · 350 K 64.0 의 골이 있는 물결 (단조 아님) [판독] — 본문은 '거의 일정' 으로만 씀.

### 3d. Si 선열팽창 α_L (`Fig. 6` · p6) — 단위 10⁻⁶ K⁻¹

| T | MTP 고전 | MTP-PIMD | MS 고전 | MS-PIMD | QHA | Middelmann [53] | Batchelder [54] | 'Okada' [51] 곡선 |
|---|---|---|---|---|---|---|---|---|
| 30 K | 4.60 | −0.02 | 3.86 | +0.10 | (40 K) −0.10 | −0.05 | −0.04 | (24 K) −0.07 |
| 70 K | 4.68 | −0.42 | 3.92 | −0.27 | (60 K) −0.31 | −0.48 (73 K) | **−0.64** | (62 K) −0.45 |
| 90 K | 4.69 | **−0.56** | 3.95 | −0.24 | (80 K) −0.35 | −0.41 (94 K) | (80 K) −0.58 | (94 K) −0.31 |
| 110 K | 4.76 | −0.05 | 3.97 | −0.24 | (100 K) −0.16 | −0.16 (113 K) | (120 K) +0.07 | (105 K) −0.20 |
| 200 K | 4.87 | 1.66 | 4.11 | 1.88 | 1.83 | 1.45 (203 K) | 1.25 | (199 K) 1.54 |
| 300 K | 4.96 | **2.91** | 4.20 | **2.73** | 3.13 | **2.60** (299 K) | 2.64 | (304 K) 2.66 |
| 450 / 500 K | 4.98 (450) | 3.81 (450) | 4.35 (500) | 3.65 (500) | 4.23 (500) | — (≤ 299 K) | — (≤ 320 K) | (508 K) 3.62 |

전부 [판독]. 읽는 법:
- **음의 열팽창 구간**: MTP-PIMD 30–110 K (120 K 에서 +0.03) · MS-PIMD 50–110 K (30 K 는 +0.10) · QHA 40–100 K · Middelmann ≈18–123 K · Batchelder 30–≈110 K [판독]. 본문 "about 30 to 110 K" [인쇄 p6] 는 MTP-PIMD 에 맞는 서술.
- **바닥 깊이**: MTP-PIMD −0.56 (90 K) 은 실험 −0.48 (Middelmann) ~ −0.64 (Batchelder) 사이 · MS-PIMD −0.27 (70 K) 은 얕음 · QHA −0.35 [판독].
- **MTP-PIMD 저온 점의 흔들림**: 70 K −0.42 → 80 K −0.18 → 90 K −0.56 → 100 K −0.41 (이웃 점끼리 0.2–0.4 오르내림) [판독] — 효과 크기 (≈0.5) 와 같은 자릿수. 오차 막대는 범례에 그려져 있으나 그림에서 마커보다 작거나 안 보임 [판독].
- **300 K**: MTP-PIMD 는 실험보다 +10–12 % · MS-PIMD +3–5 % [카드 산술] ("MS-PIMD … almost exactly match" [인쇄 p7]).
- **고전 MD 두 MLIP 차**: MTP 4.5–5.0 ↔ MS 3.9–4.3 — 같은 고전 동역학에서 퍼텐셜만으로 ≈ 15 % 다름 [판독 · 카드 산술] (본문 언급 없음).
- **곡선 범위**: MTP-PIMD 450 K 까지 · MS-PIMD 500 K 까지 [판독] — 서론 "LTE … up to 450 K" [인쇄 p2] 는 Si-MTP 기준 (LiH `Fig. 5` 는 550 K 까지).

### 3e. Si 격자상수 · 비용 (p6 · p7)

| 항목 | 값 | 표지 |
|---|---|---|
| Si 고전–양자 격자상수 차 | **0.009 (≈0.2 % of a(0))** (정식본 단위 없음 · 프리프린트 Å) | [인쇄] p6 — ⚠ Si a(T) 그림 · 표 없음 · 본문은 "(Fig. 6)" 를 붙였지만 `Fig. 6` 은 α_L 그림 (§10 ⑤) |
| LiH 대 Si NQE 비 | 0.094 / 0.009 ≈ 10 배 → "decrease … with increasing atomic mass" | [인쇄] · [카드 산술] |
| Si DFT-PIMD 비용 | **> 10⁸ CPU 시간** | [인쇄] p7 (위첨자 확인 — txt_p7_cpu_hours 크롭) · 셈 근거 [미확인] |
| Si MTP-PIMD 비용 | **≈ 10⁴ CPU 시간** (AIMD · 능동 학습 포함) | [인쇄] p7 · 온도 · 비드 · 길이별 분해 [미확인] |

## 4. 방법

### 4a. PIMD (식 (1)–(4) · p2)
- 고리 고분자 해밀토니안 H_P = H_P⁰ + V_P (`eq_1`) · H_P⁰ = Σ_i Σ_j [m_i ω_P² (r_j⁽ⁱ⁾ − r_{j+1}⁽ⁱ⁾)²/2 + (p_j⁽ⁱ⁾)²/2m_i] (`eq_2`) · V_P = Σ_j V(r_j⁽¹⁾…r_j⁽ᴺ⁾) (`eq_3`) · 주기 조건 r₁ = r_{P+1} · ω_P = k_B T P/ħ [인쇄].
- 비드 수 규칙 **P ∼ ħω_max/k_BT** (`eq_4` · Markland & Ceriotti [5]) — "양자성" 지표. 실제 계산은 **× 1.7** ("empirically found … balance between the accuracy … and its speed" [인쇄 p4] · 프리프린트는 "For the better convergence … in all the cases considered" [pre p4]).
- 열 · 압력 조절기 종류 (PILE 등) · 중심 (centroid) 압력 추정자 · 비드 수 축약 (RPC 등) 은 [미확인].

### 4b. MTP (식 (5)–(9) · p2)
- 국소 에너지 합 E = Σ_i V(n_i) (`eq_5`) · V = Σ_α ξ_α B_α (`eq_6`) · 모멘트 텐서 서술자 M_μ,ν = Σ_j f_μ(|r_ij|, z_i, z_j) r_ij⊗…⊗r_ij (`eq_7`) · f_μ = Σ_β c^(β) Q^(β) (`eq_8`) · Q^(β) = T^(β)(|r_ij|)(R_cut − |r_ij|)² (Chebyshev · `eq_9`) [인쇄].
- 수준 lev M_μ,ν = 2 + 4μ + ν · MTP 수준 d = lev B_α ≤ d 인 기저만 [인쇄]. 반경 매개변수 수는 원소 종 수의 제곱으로 늘어남 [인쇄 p2].
- 이 논문: LiH 16 수준 (222) · Si 24 수준 (913) [인쇄 p4] — 단원소 Si 가 더 높은 수준. 수준을 고른 근거 · 수준별 오차 [미확인] (프리프린트는 Si 에 "In order to obtain most accurate results" 라고만 [pre p4]).

### 4c. 학습 · 외삽 등급 · 능동 학습 (식 (10)–(12) · Algorithm 1 · p3)
- 손실 = Σ_k [w_e (E_k^DFT − E_k)² + w_f Σ_i |f^DFT − f|² + w_s Σ |σ^DFT − σ|²] (`eq_10`) · w_e 1.0 · w_f 0.01 · w_s 0.001 (기본값) [인쇄 p4].
- 행렬 B = ∂E_k/∂θ_j (`eq_11`) → maxvol [55] 로 부피 최대 m×m 부분행렬 A → 외삽 등급 **γ(x*) = max_j |c_j| · c = (∂E/∂θ) A⁻¹** (`eq_12`) — 'x* 를 넣으면 |det A| 가 몇 배까지 커지나' [인쇄 p3].
- 규칙: γ < γ_th → 버림 · γ_th ≤ γ ≤ γ_cr → 사전 선택 모음에 넣고 계속 · γ > γ_cr → 클라이언트 멈춤 (i-PI 서버도 멈출 수 있음) → maxvol 로 선택 → DFT → 재학습 → 다시 PIMD · 선택 0 이면 끝 (`alg_1`) [인쇄 p3].
- **γ_th = 2.1 · γ_cr = 10** — 원 논문 [18] 과 RPMD+AL-MTP 논문 [38] 에서 가져옴 [인쇄 p3] (프리프린트는 [18] 만).
- 능동 학습 단계: ① 고전 MD (P = 1) 500 K → ② PIMD 100 K (LiH P = 30 · Si P = 16) [인쇄 p4]. 즉 **PIMD 능동 학습은 100 K 한 온도뿐** — 10–550 K 생산 계산의 다른 온도에서 γ 를 감시했는지 [미확인].

### 4d. MLIP-2–i-PI 인터페이스 (p3 · `Fig. 1`)
- i-PI = 서버 (핵 좌표 전개) · MLIP-2 = 클라이언트 (에너지 · 힘 · 응력) · 소켓 통신 · 비드를 여러 클라이언트에 나눔 (다중 스레드) · 많은 클라이언트를 여러 코어에서 동시에 [인쇄 p3].
- 능동 학습은 클라이언트가 γ 를 계산하는 방식으로 PIMD 안에 들어감 [인쇄 p3].
- MatterSim 은 ASE 의 i-PI 인터페이스로 연결 [인쇄 p4].

### 4e. DFT · 대조
- VASP · PAW [57,58] · "Perdew-Burke-Ernzerhof functional [59]" [인쇄 p4] — ⚠ 참고문헌 [59] 는 PBE 원 논문이 아니라 Perdew 외 2005 "Prescription for the design and selection of density functional approximations" (§10 ⑥). vdW 보정 · 스핀 · PAW 전위 종류 [미확인].
- MatterSim-v1.0.0-1M ("mini version … fastest calculations") · 'out-of-the-box' (미세조정 없음) [인쇄 p4]. MatterSim 의 학습 범함수 · 자료는 본문에 [미확인].
- QHA: "QHA-DFT approach" · phonopy [48,49] [인쇄 p2 · p4] — 초격자 · 부피 점 수 · 상태방정식 · k 메시 · 범함수 전부 [미확인].
- 생산 MD: 0.5 fs · 등방 압력조절 0 GPa · 온도마다 30 ps (뒤 25 ps) [인쇄 p4]. 독립 반복 · 오차 산정 방식 [미확인]. α_L 을 a(T) 에서 어떻게 미분했는지 (이웃 점 차분 · 맞춤) [미확인] · a₀ 를 어떻게 정했는지 (0 K 점이 없음) [미확인].

## 5. 결과 — 섹션별

### 5.1 MTP 검증 (2.5.3 · `Fig. 2` · `Table 1` · p4–p5)
- 에너지 · 힘 산점도가 대각선에 붙고 (PCC ≥ 0.9985) 포논 띠가 DFT 와 겹친다 [인쇄 · 그림]. LiH 포논: 음향 ≤ ≈16 THz · 광학 ≈17.5–34 THz · Γ 의 광학 가지가 ≈17.5–18 THz 에서 겹침 (LO–TO 갈라짐 안 보임) [판독]. Si: 최대 ≈15.1 THz (Γ) [판독].
- 판정 문장: "MTP-calculated and DFT-calculated values correspond to each other both for LiH and Si" [인쇄 p4] — 시험 집합 없음 (§3a).

### 5.2 양자 극한 수렴 (3.1 · `Fig. 3` · `Fig. 4` · p4–p6)
- P 를 늘리면 고전 (P = 1) 의 거의 직선인 a(T) 가 위로 옮겨 가며 저온에서 평평해짐 — 영점 진동에 의한 격자 재규격화 [인쇄 · 그림].
- 저온일수록 NQE 가 크고 필요한 P 도 큼 · 100 / 200 / 400 K 에서 16 / 8 / 4 비드면 충분 → 식 (4) 그대로 쓰면 되나 "slightly higher value of P" 권장 [인쇄 p5]. 정량은 §3b (충분 = NQE 이동의 85–93 %).
- RDF (식 13 · `Fig. 4` · 50 K): 고전 = 좁고 높은 봉우리 · P 가 늘면 넓어지고 낮아짐 · P₅₀ = 56 (파선) 로 수렴 [인쇄 · 그림]. 첫 봉우리 높이 P = 1 → P₅₀: **Li–H 4.31 → 1.91 (r 2.00 → 2.03 Å)** · **Li–Li 2.07 → 1.19 (2.83 → 2.89 Å)** · **H–H 2.02 → 0.72 (2.82 → 2.88 Å)** [판독]. 봉우리 자리 이동은 격자 팽창과 맞음: a/2 = 2.002 → 2.043 · a/√2 = 2.831 → 2.890 Å (50 K 의 a [판독] 로 [카드 산술]). H–H 가 가장 넓어짐 (가장 가벼운 짝). 수렴을 숫자로 잰 지표는 없음 ("clearly shown" [인쇄 p6]).

### 5.3 LiH 열팽창 (3.2 · 식 14 · `Fig. 5` · p6)
- α_L = (1/a₀) ∂a/∂T (`eq_14`) [인쇄].
- 고전 MD: 두 MLIP 모두 α_L ≈ 일정 · 매우 큼 → "classical MD modeling is applicable only for temperatures at which the zero-point energy is comparable to or lower than the thermal energy" [인쇄 p6]. 원인 = P = 1 의 거의 선형 a(T) (`Fig. 3`).
- PIMD: MTP-PIMD ≈ Jex 실험 · MS-PIMD 약간 큼 · QHA 는 ≈150 K 위에서 과대 (비조화 증가 탓) [인쇄 p6]. QHA 주의 [63] · Si 는 비조화를 신중히 [1] (정식본에서 더한 문장 · §19) [인쇄 p6]. 숫자는 §3c.

### 5.4 Si 열팽창 (3.3 · `Fig. 6` · p6–p7)
- 고전–양자 격자상수 차 0.009 ≈ 0.2 % (LiH 의 1/10) → NQE 는 원자 질량이 클수록 작음 [인쇄 p6].
- 그래도 α_L 은 고전 MD 가 높고 거의 일정 (≈4.5–5.0 MTP · 3.9–4.3 MS [판독]) · PIMD 만 ≈30–110 K 음의 열팽창을 냄 → 두 MLIP 모두 검출 · Okada & Tokumaru [51] 와 일치 [인쇄 p6–p7].
- 200 K 위: MTP-PIMD 약간 큼 · MS-PIMD 거의 같음 · QHA 과대 (비조화) [인쇄 p7]. 숫자는 §3d.

### 5.5 결론 · 비용 (4 · p7)
- MLIP-2 가 i-PI 클라이언트로 동작 · 능동 학습 + 병렬 클라이언트로 효율 [인쇄].
- Si: DFT-PIMD > 10⁸ ↔ MTP-PIMD ≈ 10⁴ CPU 시간 (AIMD · 능동 학습 포함) — MTP 의 빠르기 근거는 [64] (Zuo 2020 벤치마크) [인쇄 p7].
- "it is sufficient to use P = P_T = ħω_max/k_BT replicas" [인쇄 p7] — `Fig. 3` 캡션의 1.7 배와 다름 (§10 ③).

## 6. 논지 (논문이 말하는 그림)

PIMD 는 비드 수만큼 힘 계산이 늘어 DFT 로는 못 한다 → 빠른 MLIP 가 필요 → MTP 는 빠르고 적은 자료로 학습되며 (자기 그룹 [46] · [47] 인용) 외삽 등급 γ 로 '모르는 구조' 를 스스로 고른다 → 그래서 PIMD 궤적 자체에서 학습 구조를 뽑는 능동 학습을 붙였다 → LiH (H 가 가벼워 NQE 큼) · Si (음의 열팽창이 NQE 시험대) 에서 고전 MD 는 틀리고 PIMD + MTP 가 실험을 따른다 → 범용 MLIP (MatterSim) 도 PIMD 에 넣으면 정성은 맞다.

## 7. 우리 DFT · MLIP 대조

### 7a. 무엇이 짝이 되나
| 이 논문 | 우리 쪽 (위치만) | 관계 |
|---|---|---|
| MatterSim 미니판 · 'out-of-the-box' 를 PIMD 에 | 우리 MLIP-MD 엔진 UMA-s-1p1 (`omat`) · `comparison_vs_ours.md` §J-0b · 벤치 `db/properties/mlip_bench_li3ps4_uma.json` | 같은 자리 (범용 MLIP 를 미세조정 없이) — 이 논문은 열팽창 (2 차 미분량) 에서 범용 MLIP 가 정성은 맞고 정량은 +3 ~ +35 % 흔들림을 보인 한 사례 (LiH · Si 만) |
| 고전 MD (P = 1) 열팽창 · 격자상수 | 우리 NPT MLIP-MD 는 전부 고전 (비드 없음) — 격자상수 · 밀도를 MD 에서 뽑는 경우 | ⚠ 방향만: 고전 MD 는 영점 팽창이 빠져 격자상수가 작고 (LiH 10 K 에서 −2.3 % · 550 K 에서도 −0.55 %) α_L 은 저온에서 과대. 우리 계 (Li₆PS₅Cl 등) 의 크기는 이 논문에 없음 [미확인] |
| MTP 능동 학습 (γ_th 2.1 · γ_cr 10) | 우리는 MLIP 를 자체 학습하지 않음 (UMA 사용) · 문헌 짝: `kim2024_mtp_argyrodite_disorder_gb` (γ_select 5 · γ_break 20 · argyrodite) · `lai2025_haml_li_metal_lpscl_interface_doping_seFO` (γ ≥ 10 고체 · 20 액체) | 문턱 값이 그룹마다 2–4 배 다름 (§7b) |
| 고전 MD 저온 α_L 과대 (LiH 100 K: 고전 70.1 ↔ PIMD 8.9 ×10⁻⁶ K⁻¹ [판독]) | `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` 의 Li₆PS₅Cl 고전 DPMD 열팽창 (100 K 부터 · 그 카드 §3b) 과 '저온 격자 수축 효과' (그 카드 §10) | ⚠ 방향만 이어짐 [카드 해석]: 고전 NpT 는 저온 격자를 영점 팽창 없이 주므로 그 카드의 저온 수축 효과 일부가 고전 근사 몫일 수 있다 — Li₆PS₅Cl 의 크기는 두 논문 어디에도 없음 [미확인] |
| 비드 수 규칙 (×1.7) | 해당 없음 (우리 PIMD 0) | — |

### 7b. 능동 학습 문턱 대조 (카드 셋 · 값은 각 카드에서)
| 카드 | 하한 (넣기 시작) | 상한 (멈춤) | 계 | 위치 |
|---|---|---|---|---|
| 이 논문 | γ_th **2.1** | γ_cr **10** | LiH · Si (PIMD) | p3 |
| `kim2024_mtp_argyrodite_disorder_gb` | γ_select **5** | γ_break **20** | Li₆PS₅X 입계 (NPT 300–900 K) | 그 카드 §4 |
| `lai2025_haml_li_metal_lpscl_interface_doping_seFO` | — | γ ≥ **10** (고체) · **20** (액체) | Li\|Li₆PS₅Cl 계면 | 그 카드 INDEX 행 |

읽는 법: 같은 MLIP-2 의 γ 인데 하한이 2.1 ↔ 5 로 다르다 — 낮은 하한은 학습 구조를 더 많이 (더 보수적으로) 고른다. 이 논문의 Si PIMD 단계가 13 개만 고른 것은 (§3a) 앞 단계 (고전 500 K · +235) 가 이미 넓게 덮었기 때문으로 저자가 적음 ("significantly fewer" [인쇄 p4]) — 이유 해석은 [미확인].

### 7c. 우리 값 — 위치만 (프로토콜 §6)
- 우리 Li₆PS₅Cl 격자상수 · 열팽창 수치는 이 카드에 쓰지 않는다. 위치: `litdb/our_dft_baseline.md` (PBE 격자) · `comparison_vs_ours.md` §J-0b (UMA 사양) · §J-2 (축 A 로는 '스케일만').
- 이 논문의 LiH · Si 값은 argyrodite 물성 4 축 (A–D) 에 넣지 않는다 (재료 다름).
- 판정 블록: `comparison_vs_ours.md` Ref key `[Solov26PIMD]` · §J-123 (방법 원전 · 4 축 행 없음). DEM 쪽 행 없음 (§11).

## 8. 재현 체크리스트

### 8a. MTP 학습
- [ ] AIMD 2 ps · 1 fs (LiH 300 eV Γ) → 비상관 40 구조 → 단일점 (LiH 650 eV k 2×2×2 · Si 500 eV k 4×4×4) → maxvol 추가 (LiH 203 · Si 115) [인쇄].
- [ ] MTP LiH 16 수준 · R_min 1.42 · R_cut 5 Å / Si 24 수준 · R_min 2 · R_cut 5 Å (단위는 프리프린트) · w_e 1 · w_f 0.01 · w_s 0.001 [인쇄].
- [ ] 능동 학습 ① 고전 MD NVT 500 K 0.5 fs → ② PIMD NVT 100 K (P = 1.7 ħω_max/k_BT → LiH 30 · Si 16) · γ_th 2.1 · γ_cr 10 [인쇄].
- [ ] AIMD 온도 · 앙상블 · 시험 집합 · 학습 epoch · 수렴 기준 — [미확인].

### 8b. PIMD 생산
- [ ] NPT (등방 0 GPa) · 0.5 fs · 30 ps (뒤 25 ps) · 온도 격자 = `Fig. 3` 의 10 · 25 · 50 · 75 · 100 · 125 · 150 · 200–550 K (50 K 간격) [판독] · P = 1.7 ħω_max/k_BT [인쇄 캡션].
- [ ] 열 · 압력 조절기 · 독립 반복 · α_L 미분 방법 · a₀ — [미확인].
- [ ] Si 생산 온도 격자 (`Fig. 6` · 10 K 간격 10–150 K · 이후 50 K) [판독].

## 9. Figure set

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | 흐름도 — Initial fit (AIMD → Selection → DFT → Training → Initial MTP) · Active learning (i-PI ⇄ MLIP 여러 클라이언트 → Maxvol Selection → DFT → Training · N_sel ≠ 0 이면 반복) · Usage (i-PI ⇄ MLIP → 물성) | MLIP 를 MD 안에서 학습시키는 고리의 그림 — 우리가 자체 학습으로 갈 때의 틀 |
| 2 | LiH · Si: DFT ↔ MTP 에너지 · 힘 산점도 (RMSE · PCC) + 포논 띠 (MTP 빨강 · DFT 파랑) | ħω_max 를 포논 띠에서 읽는 법 (LiH ≈34 · Si ≈15.1 THz [판독]) · ⚠ 학습 집합 위 검증 · LiH Γ LO–TO 갈라짐 없음 |
| 3 | LiH a(T) — P = 1 · 2 · 4 · 8 · 16 · P_T (10–550 K) | 고전 MD 격자상수가 얼마나 작게 나오는지의 크기 감각 (10 K −0.094 · 550 K −0.023 Å [판독]) · 비드 수 수렴 시험의 꼴 |
| 4 | LiH 50 K 부분 RDF (Li–Li · Li–H · H–H) — P = 1 · 2 · 4 · 8 · 16 · P₅₀ = 56 | 고전 MD RDF 봉우리가 저온에서 2–3 배 높게 나오는 예 (Li–H 4.31 대 1.91 [판독]) — RDF 를 실험 (중성자 · X 선) 과 견줄 때의 주의 |
| 5 | LiH α_L(T) — 왼쪽 MTP · 오른쪽 MS: 고전 MD (빨강) · PIMD (초록) · QHA (노랑) · Jex 실험 (파란 점선) | 범용 MLIP (MS) 대 학습 MLIP (MTP) 의 열팽창 정확도 대조 · QHA 가 비조화로 벗어나기 시작하는 온도 (≈150 K) |
| 6 | Si α_L(T) — 같은 배치 · 실험 셋 (Middelmann 보라 · Batchelder 파랑 · Okada 주황 점선) | 음의 열팽창 ≈30–110 K 를 PIMD 로만 재현 · MTP-PIMD 저온 점 흔들림 (§10 ⑦) · 프리프린트와 7 점 다름 (§19) |
| Table 1 | 훈련 RMSE (에너지 · 힘 · 응력) | MTP 학습 정확도 보고 꼴 — 시험 RMSE 칸이 없다는 점까지 |
| Algorithm 1 | 능동 학습 반복 (γ_th · γ_cr · maxvol · n_presel) | γ 문턱 · 멈춤 조건 명세 |

식 크롭: `eq_1`–`eq_3` (고리 고분자) · `eq_4` (비드 규칙) · `eq_5`–`eq_9` (MTP) · `eq_10` (손실) · `eq_11`–`eq_12` (maxvol · γ) · `eq_13` (RDF) · `eq_14` (α_L). 프리프린트 대조 크롭: `fig_2_preprint` · `tab_1_preprint` · `fig_6_preprint`.

## 10. 비판 (원문 문제 · 카드 문제로 기록)

① **검증이 학습 집합뿐** — 'Train RMSE' 만 · 산점도도 학습 구조 [인쇄 p4 · `Table 1` · `Fig. 2` 캡션]. 시험 집합 · 생산 궤적 위 γ 분포 · 위원회 산포 없음. "correspond to each other" 판정은 적합 정도이지 일반화가 아님.

② **능동 학습 온도 하나** — PIMD 단계는 100 K 한 점 (LiH P = 30 · Si P = 16) [인쇄 p4]. 생산은 10–550 K 인데 다른 온도에서 γ 를 감시했는지 · 학습 집합 밖 구조가 나왔는지 [미확인]. 특히 10 K 의 P ≈ 280 [카드 산술] 고리는 100 K · P 30 고리보다 훨씬 퍼짐 (H).

③ **P_T 정의가 두 개** — `Fig. 3` 캡션 · 방법 (p4) 은 P = 1.7·ħω_max/k_BT · 결론 (p7) 은 "P = P_T = ħω_max/k_BT" [인쇄]. 3.1 절 본문 (p5) 은 식 (4) 의 P 로 충분하지만 "slightly higher" 권장. 결론 문장만 인용하면 1.7 배를 빠뜨린다. 또 p5 의 "P = P₀" 는 정의 없는 기호.

④ **'0 K' 값** — 본문 "at a temperature of 0 K: … 3.990 … 4.084" [인쇄 p5] 인데 `Fig. 3` 최저 점은 10 K (3.993 · 4.087 [판독]). PIMD 는 0 K 를 직접 못 돈다 (P → ∞). 두 값이 그림보다 각 3 mÅ 낮다 — 외삽했다면 방법이 없음. 차 0.094 는 그림과 같음. 정식본에서 격자상수 · R_min · R_cut 의 단위 (Å) 가 빠짐 (프리프린트엔 있음).

⑤ **Si 0.009 의 근거 그림 없음** — Si 격자상수 a(T) 는 그림 · 표 어디에도 없는데 정식본 p6 은 문장 끝에 "(Fig. 6)" 를 달았다 (`Fig. 6` = α_L) [인쇄]. 프리프린트에는 이 괄호가 없음.

⑥ **참고문헌 오류 둘** — (a) "Perdew-Burke-Ernzerhof functional [59]" 의 [59] 는 Perdew, Ruzsinszky, Tao, Staroverov, Scuseria, Csonka 2005 *J. Chem. Phys.* 123, 062201 ("Prescription for the design and selection of density functional approximations") — PBE 원 논문이 아님 (프리프린트 [54] 도 같음). (b) [46] 과 [64] 가 같은 논문 (Zuo 외 2020 *J. Phys. Chem. A* 124, 731 "Performance and cost assessment of machine learning interatomic potentials") 중복 [인쇄 p8].

⑦ **Si MTP-PIMD 저온 점 흔들림 · 오차 없음** — 70–100 K 에서 이웃 점이 0.2–0.4 ×10⁻⁶ K⁻¹ 오르내림 (§3d) — 음의 열팽창 바닥 깊이 (≈0.5) 와 같은 자릿수. 오차 산정 방식 · 반복 수 미기재 [미확인]. 게다가 정식본과 프리프린트의 MTP-PIMD 값이 이 구간 (80–140 K) 일곱 점에서만 다르고 본문 · 방법에 재계산 언급이 없음 (§19 ②). "detect this effect" 결론은 서지만, 바닥 깊이 · 구간 끝 (110 K) 을 이 그림에서 정량으로 인용하기는 어렵다.

⑧ **Okada & Tokumaru [51] 와의 '높은 일치'** — 그 논문 제목은 "… between 300 and 1500 K" [인쇄 · 참고문헌 p8] 인데 `Fig. 6` 의 'Okada' 곡선은 24 K 부터 그려져 음의 열팽창 구간 (−0.45 · 62 K [판독]) 을 포함한다. 300 K 아래 부분이 그 논문의 측정인지 · 맞춤식의 외삽인지 원문에 없음 [미확인 · 원문 확인 필요 — Okada 1984 원문 없음]. 음의 열팽창 '일치' 의 근거로는 Middelmann [53] · Batchelder [54] 곡선을 쓰는 편이 안전 (둘 다 6–7 K 부터 측정 · 제목 기준).

⑨ **QHA 설정 0** — "QHA-DFT approach" · phonopy 만 [인쇄]. 초격자 · 부피 점 · EOS · 범함수 · 같은 DFT 설정인지 미기재 → "QHA 는 비조화 때문에 과대" 해석을 다른 원인 (부피 점 · 범함수) 과 가를 수 없음.

⑩ **LiH 포논 Γ 점 LO–TO 갈라짐 없음** — `Fig. 2` LiH 의 Γ 광학 가지가 ≈17.5–18 THz 에서 겹친다 [판독]. 이온 결정 LiH 에서 비해석 보정 (NAC) 을 안 넣은 것으로 보임 [추정 · 원문 언급 없음]. MTP 는 국소 (R_cut 5 Å) 라 장거리 쿨롱을 담지 않음 — ħω_max 를 이 띠에서 읽으면 Γ LO 가 빠질 수 있다. 다만 최대값 (DFT ≈34.1 · MTP ≈33.5 THz) 은 Γ 가 아닌 X–Γ 사이에서 나와 ħω_max 0.142 eV 자체는 이 띠와 맞음 [판독 · 카드 산술 34.1 × 4.136 = 141 meV]. 그 봉우리에서 MTP 가 DFT 보다 ≈0.6 THz 낮다 [판독].

⑪ **MatterSim 판 · 대조 조건** — 'mini' 1M 판을 썼다 (빠르기 때문) [인쇄 p4]. 더 큰 판 · 미세조정판과의 차이는 안 봄. MS 가 LiH 에서 덜 맞는 이유 (학습 자료 · 범함수) 논의 없음.

⑫ **비용 비교의 근거** — "DFT-PIMD > 10⁸ CPU-hours" 는 추정 방식 없이 제시 [인쇄 p7]. MTP-PIMD 10⁴ 도 온도 · 비드 · 길이 분해 없음.

⑬ (사소) 식 (4) 값 16.6 · 8.3 은 ħω_max 0.142 eV 로 다시 세면 16.5 · 8.2 [카드 산술] — 0.143 eV 를 쓴 듯. Si 의 P = 16 (100 K) 은 1.7 × 0.063/(k_B·100 K) = 12.4 [카드 산술] 와 다름 — 고른 근거 [미확인].

## 11. DEM · 압밀 관점 (DEM 트랙)

**내용 0** — 입자 · 접촉 · 압력 · 기공 · 가공 · 탈압 어느 것도 없다. 압력은 PIMD 의 0 GPa 등방 압력조절뿐이다. DEM 질문 (k · l) 에 줄 문장도 없다 (DEM 을 쓰지도, 언급하지도 않음).
DEM 쪽으로 넘길 수 있는 유일한 끈은 **열팽창 계수** 이지만, LiH · Si 값이라 우리 재료 (LPSCl · NCM) 의 DEM 열응력 입력이 될 수 없다 (재료 다름 · 절대값 전이 불가). 그래서 `comparison_vs_ours_DEM.md` 에는 행을 만들지 않는다.

## 12. 고른 의도 대조 (1저자 묶음 · 대기열 메모)

1저자 업로드 (12-18 · 'A4') 와 메모 ("arXiv PDF 확보. 별도 부속자료 확인되지 않음") 에 **고른 의도 문장이 없다** · 후보 표 (`S8_candidates.md`) · 위시리스트에도 이 논문 행이 없다 (git grep 0 건). 그래서 의도 대조는 **없음** 으로 둔다 — 지어내지 않는다.
대신 1저자 메모의 사실 두 가지를 대조한다.

| 메모 | 원문 | 판정 |
|---|---|---|
| "별도 부속자료 확인되지 않음" | 정식본 · 프리프린트 모두 SI 언급 0 · 자료는 튜토리얼 저장소 [56] | **채움** (SI 없음 맞음) |
| arXiv 2505.14245 = 이 논문 | 프리프린트 표지 arXiv:2505.14245v1 [cond-mat.mtrl-sci] 2025-05-20 · 제목 · 저자 같음 · 정식본은 CPC 319, 109902 | **채움** (정식본으로 카드 · 차이는 §19) |

## 13. 자세한 분석 — 우리 계획에 무엇을 주나

- **단계 0 – 7 · 후보 D0 – M0 · U0 – U6 · R1 – R7 (DEM / MPM 압밀 계획)**: 줄 것 없음 — 원자 규모 열물성 논문이다. 랩 기준 (순수 SE 기공률 10–13 % · LPSCl 진밀도 1.64 g/cm³) · 우리 DEM (18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa) · MPM (E 1.53 · σ_y 0.30 · ν 0.49) 과 나란히 놓을 숫자 없음.
- **흐름 밖: MLIP-MD 규약** (우리 연구 전반):
  - 고전 MLIP-MD 로 격자상수 · 밀도를 뽑을 때 '영점 팽창이 빠진다' 는 계통 오차의 방향 · 크기 감각 (H 를 가진 LiH 에서 10 K −2.3 % · 550 K −0.55 % · Si 는 −0.2 %) [판독 · 인쇄]. Li₆PS₅Cl 은 H 가 없고 무거운 원소 (P · S · Cl) 가 많아 LiH 보다 작을 것으로 보이나 이 논문 근거로 말할 수 없음 [미확인].
  - litdb 의 Li₆PS₅Cl 고전 DPMD 열팽창 카드 (`li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd`) 를 읽을 때의 조건절 — 저온 (≲ 300 K) 열팽창 · 격자 수축은 고전 근사 몫을 가를 수 없다 [카드 해석].
  - 범용 MLIP 를 미세조정 없이 2 차 미분량 (열팽창) 에 쓸 때의 오차 폭 한 예 (+3 ~ +35 %) — 우리 UMA 의 탄성 · 열팽창 활용에 '정성만' 조건절의 근거.
  - 능동 학습 문턱 (γ_th 2.1 · γ_cr 10) 과 단계 설계 (고온 고전 MD → 저온 PIMD) — 자체 MLIP 학습으로 갈 때 출발점.
- **결과 전 대조 항목**: 없음 (우리 계 값 0).

## 14. 적용 인사이트

1. **검증 보고 꼴**: 이 논문처럼 훈련 RMSE 만 내면 판정이 약하다 — 우리가 MLIP 를 학습하면 시험 집합 RMSE + 생산 궤적 γ (또는 위원회 산포) 분포를 같이 낸다 (§10 ①). 근거: `Table 1` 열 이름 · p4.
2. **비드 수 '충분' 의 뜻을 숫자로**: '충분' 이 NQE 이동의 85–93 % 를 잡는 정도였다 (§3b [카드 산술]). 수렴을 말할 때는 'P_T 대비 남은 차 (mÅ)' 로 적는다.
3. **두 MLIP 고전 MD 차 15 %**: 같은 고전 동역학에서도 퍼텐셜만으로 Si α_L 이 15 % 다르다 (§3d) — 범용 대 학습 MLIP 를 바꿔 끼울 때 열물성 감도를 먼저 재 볼 것.
4. **'Okada' 곡선처럼 측정 범위 밖 실험 곡선** 을 일치 근거로 쓰지 말 것 — 실험 비교 그림에는 측정 온도 범위를 같이 적는다 (§10 ⑧).

## 15. 인용 가능 문장 (원문 · 쪽)

- "classical MD modeling is applicable only for temperatures at which the zero-point energy is comparable to or lower than the thermal energy." — p6 (`txt_p6_lih_lte_classical`)
- "it is sufficient to use 𝑃 replicas of the system defined by formula (4); however, we recommend using a slightly higher value of 𝑃 to obtain more accurate results." — p5 (`txt_p5_lattice_0K_3990_4084_beads` · `txt_p5_recommend_higher_P`)
- "if the DFT-PIMD approach requires more than 10⁸ CPU-hours for the Si system, then … the MTP-PIMD approach requires only about 10⁴ CPU-hours (including AIMD and active learning of the potential)" — p7 (`txt_p7_cpu_hours_1e8_1e4`)
- "These bounds were γ_th = 2.1 and γ_cr = 10." — p3 (`txt_p3_gamma_bounds_init_set`)
- "the key feature of the Si system is the presence of a negative LTE coefficient (volume reduction during heating) in the temperature range of about 30 to 110 K." — p6 (`txt_p6_si_0009_negative_30_110K`)

## 16. 주의

- LiH · Si 값을 argyrodite · LPSCl · NCM 값처럼 쓰지 않는다 (재료 다름 · 절대값 전이 불가).
- `Fig. 3` 결과를 '0 K 격자상수' 로 인용하지 않는다 — 최저 점 10 K (§10 ④).
- 결론의 'P = ħω_max/k_BT 로 충분' 을 인용할 때 그림 · 계산은 1.7 배를 썼다고 같이 적는다 (§10 ③).
- Si 음의 열팽창 바닥 깊이 · 구간 끝은 MTP-PIMD 점 흔들림과 판 사이 변경 때문에 정량 인용 금지 — '정성 재현' 만 (§10 ⑦ · §19).
- 비용 10⁸ ↔ 10⁴ 은 저자 추정 · 분해 없음 — 'MLIP 가 DFT 보다 10⁴ 배 싸다' 의 일반 근거로 쓰지 않는다.

## 17. 용어

- **NQE (핵양자효과)**: 원자핵을 고전 입자가 아닌 양자 입자로 다룰 때 생기는 효과 — 영점 진동 · 터널링. 가벼운 원자 (H · Li) 와 저온에서 큼.
- **PIMD (경로적분 MD)**: 양자 입자 하나를 P 개 복제 (비드) 를 용수철로 이은 고리 (ring polymer) 로 바꿔 고전 MD 로 표본 추출 → 양자 통계 평균. P = 1 이면 고전 MD.
- **비드 수 규칙**: P ∼ ħω_max/k_BT — 가장 높은 진동수 에너지가 열에너지의 몇 배인지.
- **i-PI**: 핵 운동 (PIMD 등) 을 맡는 서버 프로그램 · 힘은 소켓으로 붙은 외부 코드 (클라이언트) 가 계산.
- **MTP (모멘트 텐서 퍼텐셜)**: 원자 주변을 모멘트 텐서로 서술하고 그 축약을 선형 기저로 쓰는 MLIP (MLIP-2 패키지).
- **외삽 등급 γ (maxvol)**: 새 구조를 학습 집합에 넣으면 '가장 독립인 행 집합' 의 부피 (|det A|) 가 몇 배 늘어나는지 — 1 보다 크면 학습 범위 밖.
- **QHA (준조화 근사)**: 부피마다 조화 포논을 계산해 자유에너지 최소로 열팽창을 구함 — 비조화 무시.
- **선열팽창 계수 α_L**: (1/a₀) ∂a/∂T.

## 18. 참고문헌 litdb 연결

| 원문 ref | litdb | 비고 |
|---|---|---|
| [17] Shapeev 2016 MTP | ✅ `shapeev2016_moment_tensor_potentials` | 원전 |
| [13] Litman 외 2024 i-PI 3.0 | ✗ 카드 없음 | 도구 원전 — 필요하면 위시 |
| [18] Podryabinkin & Shapeev 2017 능동 학습 | ✗ 카드 없음 | γ 정의 원전 — 정독 n 후보 |
| [20] Novikov 외 2020 MLIP 패키지 | ✗ 카드 없음 | MLIP-2 |
| [50] Yang 외 2024 MatterSim (arXiv:2405.04967) | ✗ 카드 없음 | 범용 MLIP — UMA 대조군 후보 |
| [5] Markland & Ceriotti 2018 NQE 리뷰 | ✗ 카드 없음 | 비드 규칙 출처 |
| [1] Kim 외 2018 PNAS Si 음의 열팽창 · 비조화 | ✗ 카드 없음 | — |
| [46] = [64] Zuo 외 2020 MLIP 성능 · 비용 | ✗ 카드 없음 (grep 0) | 중복 인용 (§10 ⑥) |

## 19. 정식본 ↔ 프리프린트 (arXiv:2505.14245v1 · 2025-05-20) 차이

① **`Table 1` · `Fig. 2` 훈련 RMSE 가 바뀜** (설명 없음): LiH 힘 14.12 → **14.81** meV/Å · Si 에너지 0.54 → **0.55** meV/atom · Si 힘 33.40 → **34.94** meV/Å · 응력 둘 · LiH 에너지는 같음 [인쇄 · `tab_1_preprint` · `fig_2_preprint`]. 학습 집합 크기 (313 · 363) · MTP 수준 · 가중치는 두 판이 같다. 그런데 LiH 의 `Fig. 3` · `Fig. 5` 그림 값은 두 판이 소수 셋째 자리까지 같다 [판독 — 두 판 벡터 좌표 비교] → 퍼텐셜을 다시 학습했는지 RMSE 만 다시 셌는지 알 수 없음 [미확인]. 정식본 `Fig. 2` 에 PCC 가 더해짐.

② **Si `Fig. 6` 왼쪽 MTP-PIMD 일곱 점이 바뀜** (설명 없음): 80 K −0.62 → **−0.18** · 90 K −0.75 → **−0.56** · 100 K −0.35 → **−0.41** · 110 K +0.13 → **−0.05** · 120 K +0.02 → +0.03 · 130 K +0.40 → +0.14 · 140 K +0.66 → +0.52 [판독 — 두 판 벡터 좌표]. 나머지 15 점 (5–70 K · 150–450 K) · MTP 고전 MD · MS 패널 · QHA · 실험 곡선은 두 판이 같다 [판독]. 프리프린트 판에서는 110 K 가 양수라 "30 K to 110 K" 문장과 덜 맞았는데 정식본 값은 맞는다. 방법 (30 ps · 25 ps) 문장은 두 판 같음.

③ **실험 곡선**: 프리프린트 `Fig. 6` = Okada [58] 한 곡선 · 정식본 = Middelmann [53] · Batchelder [54] · Okada [51] 셋 (Okada 곡선 좌표는 두 판 같음) [판독]. 정식본 서론에 음의 열팽창 참고 [51–54] 가 더해짐.

④ **문장 바뀜**: 초록 끝 (정식본이 'LTE 가 실험 · MS · QHA 와 잘 맞는다' 를 명시) · 서론의 MTP 장점 (프리프린트 "MTPs' superior computational speed compared to … DeePMD [46] (while maintaining similar accuracy)" → 정식본 "relatively high accuracy and low computational cost in comparison with other MLIPs [46], as well as a small number of configurations required for MTP training compared to DeePMD … [47]") · ×1.7 의 이유 ("better convergence" → "balance between the accuracy … and its speed · empirically found") · γ 출처에 [38] 추가 · 방법에 "QHA-DFT approach" · "out-of-the-box" 추가 · 3.2 절 끝에 QHA 주의 문장 ([63] · [1]) 추가 · Si 0.009 문장 끝에 "(Fig. 6)" 추가.

⑤ **단위 빠짐**: 프리프린트 'R_min = 1.42 Å, R_cut = 5 Å' · '3.990Å' · '0.094Å' · '0.009 Å' → 정식본 단위 없음 (조판 손실로 보임).

⑥ **자료 공개**: 프리프린트는 MLIP-2 소스 링크 [62] 를 따로 적음 → 정식본은 튜토리얼 [56] 만. 교신 메일 주소 소속도 바뀜.

⑦ **숫자 같은 것**: γ_th · γ_cr · ħω_max · P (30 · 16) · 학습 집합 · DFT 설정 · 0.094 · 0.009 · 16.6 / 8.3 / 4.1 · 10⁸ / 10⁴ · `Fig. 3` · `Fig. 4` 범례 (P₅₀ = 56) · `Fig. 5` 전 점.

---

## 🗨️ Q&A 로그

**Q1. 이 논문이 우리 argyrodite 계산에 직접 주는 숫자가 있나?**
없다. 계는 LiH · Si 뿐이다. 주는 것은 규약 셋 — ① 고전 MLIP-MD 의 격자상수는 영점 팽창이 빠져 작게 나온다는 방향 · 크기 감각 ② 범용 MLIP 의 열팽창 정확도 한 예 ③ MTP 능동 학습 문턱 · 단계 (§7 · §13).

**Q2. 우리 UMA NPT MD 의 격자상수를 실험과 견줄 때 NQE 보정을 해야 하나?**
이 논문만으로는 크기를 못 정한다. LiH (H 포함) 는 10 K −2.3 % · 550 K −0.55 % · Si 는 −0.2 % 였다 [판독 · 인쇄]. Li₆PS₅Cl 은 H 가 없어 LiH 보다 작을 것이라는 짐작은 이 논문 근거가 아니다 [미확인]. 보고서에는 '고전 MD · 영점 팽창 미포함' 이라고 조건만 적는 것이 안전하다. litdb 의 Li₆PS₅Cl 고전 DPMD 열팽창 카드 (`li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd`) 를 인용할 때도 같은 조건을 단다 — 고전 MD 의 저온 α 가 크게 나오는 것은 이 논문 LiH 에서 70.1 ↔ 8.9 (100 K) 로 드러났다 [판독].

**Q3. '비드 16 개면 100 K 에서 충분' 은 얼마나 충분한가?**
P_T 대비 −5 mÅ (NQE 이동 0.071 Å 의 93 %) [판독 · 카드 산술]. 200 K · 8 비드 90 % · 400 K · 4 비드 85 % — 온도가 올라갈수록 '충분' 의 비율은 오히려 낮아진다.

**Q4. MatterSim 이 MTP 보다 나쁜가?**
LiH 에서는 MS-PIMD 가 200 K +35 % · 300 K +11 % 로 MTP-PIMD (+10 % · 0 %) 보다 크게 어긋났고, Si 에서는 반대로 300 K 에서 MS-PIMD (+3–5 %) 가 MTP-PIMD (+10–12 %) 보다 실험에 가까웠다 [카드 산술]. 한쪽이 늘 낫다고 할 수 없다 · MS 는 미니판 · 미세조정 없음.

**Q5. Si 음의 열팽창 재현은 믿을 만한가?**
정성 (음수 구간이 생긴다) 은 두 MLIP · QHA 모두 같아 믿을 만하다. 정량 (바닥 깊이 · 끝 온도) 은 MTP-PIMD 점이 이웃끼리 0.2–0.4 흔들리고 프리프린트 → 정식본 사이 일곱 점이 설명 없이 바뀌어 인용하기 어렵다 (§10 ⑦ · §19 ②).

**Q6. SI 를 더 받아야 하나?**
아니다. 두 판 모두 SI 를 언급하지 않는다. 빠진 것은 SI 가 아니라 방법 세부 (QHA 설정 · 열 · 압력 조절기 · 오차 산정 · AIMD 온도) 이고, 저자 튜토리얼 저장소에 일부 있을 수 있다 (열어 보지 않음).

---

## [미확인] 목록

- AIMD (첫 자료) 온도 · 앙상블 · Si AIMD 설정 세부 ("similar to those for LiH").
- 열 · 압력 조절기 종류 · 중심 압력 추정자 · 생산 궤적 독립 반복 · 오차 산정 방식.
- α_L 미분 방법 · a₀ 결정 (0 K 점 없음) · 본문 '0 K' 값 (3.990 · 4.084) 의 출처.
- QHA 설정 전부 (초격자 · 부피 점 · EOS · 범함수).
- MTP 수준 선택 근거 · 시험 집합 RMSE · 생산 온도에서의 γ 감시.
- 비드 수 온도별 실제 값 (10–550 K) · Si 의 P = 16 근거 · 비용 10⁸ · 10⁴ 의 셈.
- 프리프린트 → 정식본 사이 RMSE · Si 일곱 점이 바뀐 이유 (재학습 · 재계산 여부).
- `Fig. 6` 'Okada' 곡선 300 K 아래 부분의 출처 (측정 · 외삽) — Okada & Tokumaru 1984 원문 필요.
- DFT 의 PAW 전위 · vdW · 스핀 · 실제 쓴 PBE 문헌 (ref [59] 오인용).
