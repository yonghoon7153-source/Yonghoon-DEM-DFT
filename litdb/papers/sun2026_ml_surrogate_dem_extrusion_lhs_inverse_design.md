<!-- digest 표준 양식. ★ = 사용자가 특히 원한 항목. COMPREHENSIVE / paper-level STANDALONE digest. 깊이 기준 = galvezaranda2024_time_dependent_dl_calendering_microstructure.md · 같은 모델의 전작 = sun2026_dem_extrusion_recirculation_dry_electrode.md -->
# 압출 DEM **81 경우**를 LHS 로 뽑아 **ML 대리모형 (SVR · RF · 선형)** 을 세우고 SHAP 으로 읽고 역설계까지 — 건식 전극 3D 프린팅 필라멘트 — Sun / Fernandez / Galvez-Aranda / Chehab / Vigneaux / Franco (Energy Storage Materials 2026)

> **N-255** · 정독 339 · slug `sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design` · DOI `10.1016/j.ensm.2026.105437` · type `ML 대리모형 (scikit-learn 회귀 9 종 · SHAP · Pymoo) on DEM (LIGGGHTS · 전작 압출기 모델 그대로) + GeoDict 복셀 기술자` · PDF `1. Machine learning surrogate modeling of materials extrusion for lithium-ion battery electrode dry manufacturing.pdf` (+ SI `1. Sup …pdf` 7 쪽 + DEM 동영상 mp4 1 편) · digested `2026-12-24` · status ✅ · Open Access CC BY
> elements: C  (탄소나노섬유 · 활물질 화학식은 이 논문 본문에 없다 — 전작은 LFP)
> methods: DEM, LHS, ML surrogate (SVR · RF · Linear · Ridge · Lasso · Polynomial · KNN · DT · Voting), SHAP, Pymoo, GeoDict

> **받은 것**: 본문 14 쪽 · SI 7 쪽 (Fig. S1–S7 · Table S1–S4 · 계산 시간 한 문단) · SI 동영상 1 편 (23.32 s · 958×720 · 25 fps · H.264).
> 본문이 SI 로 넘긴 것 (Table S1–S4 · Fig. S1–S7 · 동영상) 은 **전부 받았다** — `SI 못 받음` 없음.
> **동영상은 볼 수 없어** ffmpeg 로 정지 화면 4 장 (t = 1 · 8 · 15 · 22 s) 만 뽑아 보았다 (§6-C). 소리 · 나머지 장면은 보지 않았다.
> **표지**: `[본문]` 원문에 인쇄된 값 (쪽 · 그림 · 표) · `[판독]` 그림에서 눈으로 읽은 값 (그림 안에 인쇄된 숫자도 그림 위치와 함께) · `[카드 산술]` 이 카드가 원문 값으로 계산한 값 (식을 같이) · `[카드 해석]` 이 카드의 해석 · `[미확인]` 원문에 없음.  쪽 = 인쇄 쪽 (= PDF 쪽).

---

## 0. 이 논문이 우리에게 왜 · 어디까지만 중요한가 (positioning)

**한 문장**: 같은 그룹의 압출 DEM 전작 (`sun2026_dem_extrusion_recirculation_dry_electrode` = 본문 ref [23]) 을 **"데이터 생성기"로만 쓰고**, 그 위에 **LHS 표본 → 준정상 (QSS) 기술자 → 회귀 대리모형 → SHAP → 역설계 → DEM 재검증** 사슬을 얹은 **방법 논문**이다.  새 DEM 물리는 **하나도 없다** (p.3 *"The DEM model used in this work has been previously published"*).

- **우리에게 쓸모 있는 것 (흐름 밖 · 방법)**: 우리 LHS 기술자 → ML 인계 계획과 **같은 꼴의 실제 선례**다 (`wishlist.md` 의 이 논문 줄이 그 이유로 올렸다).  특히 ⓐ **시계열을 마지막 구간 평균으로 접어 스칼라 기술자로 만드는 법** (p.5) ⓑ **출력마다 IQR 로 따로 거르는 법** (p.5) ⓒ **"짧은 DEM 앞부분 + 입력"으로 준정상 값을 맞히는 시계열 보강** (§2.8 · Fig. 8) ⓓ **대리모형 최적점을 DEM 으로 다시 돌려 상대 오차를 재는 검증** (Fig. 7 · Table S3–S4) 이 그대로 옮길 수 있는 틀이다.
- ★★ **그러나 이 논문의 검증 강도는 낮다 — 옮길 때 고쳐야 할 것** (§11 원문 문제 전수):
  1. **80/20 단일 나눔 (본문은 '무작위' 라고 적지 않았다 · 'single-split' Fig. 5) · 시험 표본 16 개** `[판독 Fig. S5–S7 · 76–78 × 0.2 와 맞음]` · 디자인 공간을 떼어 두는 시험 (holdout) **없음**.  KNN 이 시험 R² **1.000** (MAE 0.000) 인데 CV-R² 는 **−0.372** (Fig. S5).  KNN 은 시험 16 점 가운데 V_f 15 · τ_f 14 · σ_BC 14 점에서 예측 = 참값이고, V_f 의 Polynomial 도 15 점에서 같으며 두 모델이 **같은 한 점 (0.3164) 만** 틀린다 (Fig. S5–S7 점 좌표 `[판독 · 카드 산술]`).  LHS 입력은 경우마다 다르므로 "시험" 점 대부분이 그 모델의 학습에 들어 있었던 것으로 보인다 `[카드 해석]` ⇒ **이 논문의 시험 R² (RF 0.909 포함) 는 인용하지 않고 CV-R² 만 쓴다**.
  2. **"교차검증이 가장 좋은 모델을 골랐다"** 는 문장과 SI 숫자가 기공률에서 어긋난다 — Lasso CV-R² **0.528** > 고른 SVR **0.521** (Fig. S5).  **"RF · Voting 이 모든 출력에서 CV-R² 가 더 높다"** (p.9) 도 기공률 · BC 연결도에서 틀렸다 (§11-②).
  3. **역설계 검증은 목표마다 DEM 한 번으로 보인다** (표에 값 하나씩 · 시드 반복 언급 없음 `[카드 해석]`) · 상대 오차 1.10–8.08 % `[본문 Table S3–S4]`.  게다가 BC 연결도 최대화의 최적점은 **입력 상자의 꼭짓점** (r 3.000 최대 · E 75.00 최소 · ν 0.290 최소 · CED 2.50 최대 · 7000 rpm 최대) 이고, 그 DEM 결과 **0.2785** 는 학습에서 IQR 로 **이상치로 뺀 값 (0.24 · 0.27) 보다도 크다** — 대리모형이 학습 범위 밖으로 외삽한 점을 "검증" 한 셈이다 `[카드 해석 · §11-⑤]`.
  4. 기술자 셋 다 **정의가 흐리다**: void fraction 을 p.7 에서 *"복셀 입자 부피 / 전체 부피"* 로 적었다 (그 정의면 고체 분율) · BC 연결도는 *"구조 대리값이지 전도도가 아니다"* (p.4) 라면서 그림 (Fig. 4a · 8) 에서는 **"Effective Conductivity"** 로 적었다.  ★ 이 카드가 전작 11 경우의 값을 대조해 보니 **BC 연결도 ≈ σ_e / σ_BC (= 전작 GeoDict 전도도 ÷ 10 S/m)** 와 **0.002–0.004 안**으로 맞는다 (늘 이 논문 값이 조금 낮다 · §3-F) `[카드 산술]`.
- **⛔ 전이 금지선**: 공정 = **고온 용융 압출 → 3D 프린팅 필라멘트** (LIB · 전해질 종류는 본문에 없음 — 3D 프린팅 LIB 전극이라 액체 전해질로 보인다 `[카드 해석]`) · 기술자 = **응집체 구 (AM ⌀10 µm · BC 반지름 1.5–3.0 µm) 의 복셀 기공 · 굴곡도 · BC 망 연결도** · 재료 값 = **축척된 coarse-grained 값** (E_BC 75–150 **kPa** — 이 논문은 *"increased effective Young's modulus"* (p.4) 라 적고 전작 카드는 E ×1/1000 축척으로 읽었다 · 기준이 적혀 있지 않아 절대값을 쓰지 않는다 · 회전수도 축척값 — p.4 *"should not be interpreted as a direct representation of the experimental screw speed"*).  ⇒ **숫자는 하나도 옮기지 않는다.  옮길 것은 사슬의 꼴과, 그 사슬에서 이 논문이 빠뜨린 검증 단계**다.

---

## 1. 한 줄 요약

전작 압출기 DEM 에 여섯 입력 (BC 반지름 r_BC · BC 유효 영률 E_BC · BC 포아송비 ν_BC · BC–BC 점착 에너지 밀도 CED · 트윈스크류 회전수 · 주입 순서) 을 **sliced LHS 로 70 경우** 뽑고 전작 **11 경우**를 더해 **81 경우**를 돌린 뒤 (`[본문 p.4 · p.6]`), 각 경우의 출구 국소 미세구조를 **1 백만 걸음마다** GeoDict 로 재서 시계열을 만들고, **마지막 40 기록점 평균** = 준정상 (QSS) 기술자 셋 (void fraction V_f · tortuosity factor τ_f · effective BC-network connectivity σ_BC) 을 얻었다.  출력마다 IQR 이상치를 빼고 **scikit-learn 회귀 9 종**을 80/20 · 여섯 겹 격자 CV 로 겨뤄 **V_f = SVR · τ_f = RF · σ_BC = 선형 회귀**를 골랐고 (Fig. 5), SHAP 으로 **E_BC 가 V_f · σ_BC 의 으뜸, CED 가 τ_f 의 으뜸** 이라 읽었다 (Fig. 6).  대리모형 + 최적화기 (거리 최소화 · 차분 진화 · 선형 계획 · Pymoo 다목적) 로 목표 넷 (σ_BC 최대 · τ_f 최소 · V_f ≈ 0.30 · 셋 동시) 의 입력을 찾아 DEM 으로 다시 돌렸더니 상대 오차 **1.10–8.08 %** (Fig. 7b · Table S3–S4).  마지막으로 **짧은 DEM 앞부분의 시계열 통계 (기울기 · 최소 · 최대 · 평균)** 를 Ridge 입력에 더하면 준정상 값 예측이 좋아진다 (Fig. 8 · A2 · A4 에서 R² 0.772–0.939) `[본문 · 판독]`.

---

## 2. 메타

| 저자 / 소속 | 지면 | DOI | 재료계 | 방법 |
|---|---|---|---|---|
| **Pei Sun** (LRCS + LAMFA + RS2E), Francisco Fernandez (LRCS · RS2E), **Diego E. Galvez-Aranda** (LRCS · RS2E), Jean-Paul Chehab (LAMFA), **Paul Vigneaux**\* (LAMFA · PIMS CNRS IRL 3069 UBC), **Alejandro A. Franco**\* (LRCS UMR CNRS 7314 UPJV Amiens · RS2E · ALISTORE-ERI · IUF) | ***Energy Storage Materials* 91 (2026) 105437**, 14 쪽 · 접수 2026-06-19 · 수정 07-24 · 수리 08-03 · 온라인 08-04 · **CC BY** `[본문 p.1]` | `10.1016/j.ensm.2026.105437` | **두 입자 종** — AM 입자 (본문에 화학식 없음 · 반지름 5 µm) + **BC 입자 = 바인더 + 탄소나노섬유 혼합의 coarse-grained 응집체** · BC 초기 질량 분율 **0.45** `[본문 p.7–8]` | **DEM** (LIGGGHTS · Hertz + SJKR 점착 · 전작 [23] 그대로) → **GeoDict** 복셀 기술자 → **scikit-learn** 회귀 9 종 · **SHAP** (TreeExplainer · KernelExplainer) · **Pymoo** · Ridge 시계열 보강 |
| 구성 | Fig. 1–8 · Table 1 · refs 54 · SI = Fig. S1–S7 · Table S1–S4 · 동영상 1 (본문 p.4 *"case 1_3k_239"*) | | | 자금: CNRS MITI STRUDEL3D (80\|PRIME 2023) · EU Horizon DigiCell 101135486 · ANR-22-PEBA-0002 PEPR BATMAN · HPC = UPJV *"Plateforme MatriCS"* `[본문 p.13]` |
| 자료 · 코드 | *"The datasets generated during the current study are available from the corresponding authors upon reasonable request."* `[본문 p.13]` · **코드 공개 문장 없음** `[미확인]` | | | |

**계보 (litdb 안에서의 자리)**
- **DEM 모델 = 전작** `sun2026_dem_extrusion_recirculation_dry_electrode` (Sun · Vigneaux · Franco, Batter. Supercaps 2025/2026, e202500211 = 본문 ref [23]).  그 앞은 Paredes-Goyes 2024 (ref [22] · `wishlist.md` 에 이미 있음 · 카드 없음).
- **다음 단계 (같은 1 저자)**: `sun2026_fff_printing_extruded_filament_sph_dry_electrode_preprint` — 이 논문을 ref [38] 로 인용한 FFF 인쇄 원고.
- **같은 그룹 ML-on-시뮬 카드**: `galvezaranda2024_time_dependent_dl_calendering_microstructure` (ref [38]) · `galvezaranda2025_paml_vgg16_dem_slurry_drying` (ref [37]) · `vijay2025_hybrid_cgmd_dl_slurry_microstructure` · `duquesnoy2023_ml_multiobjective_manufacturing_optimization` (ref [43]) · `duquesnoy2020_calendering_ml_mesostructure_generator`.
- ★ **이 논문만의 자리**: 같은 그룹의 앞선 ML 카드들은 **DL 로 미세구조 자체 (복셀 · 시간 프레임)** 를 예측했다.  이 논문은 **스칼라 기술자 셋만** 예측하고, 대신 **입력 공간 표본 설계 (LHS) · 이상치 정책 · 해석 (SHAP) · 역설계 · DEM 재검증** 을 한 사슬로 묶었다 ⇒ 우리 **"LHS 기술자 → ML 인계"** 와 꼴이 가장 가깝다.

---

## 3. 핵심 수치 ★

### 3-A. 입력 공간 (Table 1 · p.5) — 전부 `[본문]`

| 입력 | 최소 | 최대 | 근거 · 메모 |
|---|---|---|---|
| BC 입자 반지름 r_BC (µm) | 1.5 | 3.0 | 전작은 2.5 고정 · AM 반지름 5 µm 보다 작게 · *"coarse-graining 한계를 보려고"* 변수로 (p.4) |
| BC 유효 영률 E_BC (**kPa**) | 75 | 150 | Halpin–Tsai 로 바인더 · 탄소나노섬유 성질 · 부피 분율에서 추정 (p.4) · ⚠ 전작 카드는 E ×1/1000 축척으로 읽었고 (전작 카드 §3 다) 이 논문은 *"increased"* (p.4) 라 적었다 — 기준이 없어 절대값은 쓰지 않는다 |
| BC 포아송비 ν_BC | 0.29 | 0.49 | Halpin–Tsai 와 같은 줄 (p.4) |
| BC–BC 점착 에너지 밀도 CED (kJ/m³) | 1.0 | 2.5 | *"mixture's hot-melt state"* 를 나타내는 힘장 값 · **전작 값 1.5 kJ/m³** (p.4) |
| 트윈스크류 회전수 (rpm) | 3000 | 7000 | **축소 형상 · 키운 E 에 맞춘 축척값** — 실험 회전수가 아니다 (p.4) |
| 주입 순서 | Sequential | Simultaneous | 두 값 · sliced LHS 로 두 쪽 수를 맞춤 (p.4) |

- ★ **전작 11 경우 중 다섯은 이 상자 밖에 있다** (rpm < 3000 인 F2a2500 · F2s2500 · F2a500 · E 72.38 < 75 인 F4a5000 · F4s5000 · 나머지 F1–F3 × 5000 rpm 여섯은 상자 안) `[판독 · 카드 해석]`: Fig. 3 회전수 산점도에 **≈ 500 rpm 한 점 · ≈ 2500 rpm 몇 점** 이 3000 아래에 있고, Table S1 의 2500 rpm 행 (표에는 41 로 인쇄 · 맞는 번호는 72 — §11-14) · case 73 = **500 rpm** `[본문 Table S1]`.  본문도 *"A few outlier samples … associated with the integration of the newly generated LHS samples and the cases in previous work"* (p.6).  전작 F4 의 E_BC = 72.38 kPa (전작 카드 §3 다) 도 이 상자 최소 75 보다 작다.
- 주입 순서 막대 (Fig. 3 왼쪽 위) = **≈ 40 대 ≈ 41** `[판독]`.
- r_BC · CED 주변 분포에 **한 칸만 높은 봉우리** (r ≈ 2.5 · CED ≈ 1.5 칸이 ≈ 18) `[판독 Fig. 3]` — 전작 11 경우가 r 2.5 · CED 1.5 로 같은 값을 갖기 때문 `[카드 해석]` (Table S1 의 2500 rpm 행 · case 73 도 r 2.50 · CED 1.50).

### 3-B. DEM 실행 · 기록 — `[본문 p.4–5]`

| 항목 | 값 | 표지 |
|---|---|---|
| 시간 간격 | **Δt = 2.176 × 10⁻² µs** (*"numerical stability criterion for the particle stiffness"*) | `[본문 p.4]` (전작과 같은 값) |
| 걸음 수 | **7 천만 걸음 넘게** (초기 과도 + 정상 압출) · 일부는 더 길게 | `[본문 p.4–5]` |
| 물리 시간 | **≈ 1.52 s** = 7×10⁷ × 2.176×10⁻² µs | `[카드 산술]` |
| 기록 | **1 천만 걸음부터 1 백만 걸음마다** 미세구조 표본 하나 | `[본문 p.4]` |
| QSS 평균 구간 | **마지막 40 기록점** — *"regardless of whether the simulation ended at 70 million time steps or continued for a even longer duration"* | `[본문 p.5]` |
| 7 천만 걸음 런의 마지막 40 점 | **31–70 M 걸음** (10–70 M 의 61 점 중 끝 40) | `[카드 산술]` ⚠ 1 억 걸음 런은 §11-⑦ |
| 기술자 (GeoDict) | void fraction · solid density · BC 질량 분율 · tortuosity factor · effective BC-network connectivity (다섯) → 대리모형 목표는 **셋** (solid density 는 V_f 와 \|r\| > 0.8 이라 뺐고, BC 질량 분율은 입력과 상관이 약해 목표에서 뺐다) | `[본문 p.4 · p.8]` |
| 계산 시간 | 전체 데이터셋 **벽시계 20–40 일** (*"not obtained from a systematic computational cost analysis … approximate estimate"*) · Fig. 1 의 *"~ Weeks"* vs 대리모형 *"~ Seconds"* | `[본문 SI p.2 · Fig. 1]` |
| 경우 수 | LHS **70** + 전작 **11** = **81** | `[본문 p.4 · p.6]` |
| 전작 런 회계 | 전작 12 런 중 동시-500 rpm 하나가 실패 (segfault) → **쓸 수 있는 11 = 이 논문의 "11 cases"** | `[카드 산술 · 전작 카드 §3 마-3]` |

### 3-C. 이상치 (IQR · Fig. 4b–d · Table S1 · Fig. S4)

| 출력 | 이상치 수 | 이상치 값 (그림 안 숫자) | 남은 경우 | case ID (Table S1) |
|---|---|---|---|---|
| V_f | **5** | 0.16 · 0.20 (×2) · 0.23 · 0.42 `[판독 Fig. 4b]` | 76 `[카드 산술]` | 8 · 31 · 41 · 72 · 73 `[본문]` |
| τ_f | **3** | 3.97 · 4.08 · 4.57 `[판독 Fig. 4c]` | 78 `[카드 산술]` | 8 · 41 · 72 `[본문]` |
| σ_BC | **3** | 0.00 · 0.24 · 0.27 `[판독 Fig. 4d]` | 78 `[카드 산술]` | 31 · 41 · 72 `[본문]` |

- 서로 다른 이상치 경우 = **5 개 = 81 의 6.2 %** `[카드 산술]` — 본문 *"less than 10% of the total dataset"* (p.9) 와 맞는다.
- IQR 규칙 = **[Q1 − 1.5 IQR, Q3 + 1.5 IQR] 밖** `[본문 p.5]` · 출력마다 따로 (p.5).
- 원인 (본문 p.5 · p.9): **출구 막힘으로 7 천만 걸음 안에 정상 상태에 못 감** 또는 **큰 수치 요동**.  막힘을 뺀 이유 = 실제 용융 압출기에서 오래 머물면 **고분자가 열화**하고 계산비도 는다 (p.5).
- IQR 경계선 위치 `[판독 Fig. 4]`: V_f ≈ 0.25 / ≈ 0.40 · τ_f ≈ 2.45 / ≈ 3.75 · σ_BC ≈ 0.10 / ≈ 0.23.
- ★ **전작 경우와의 대응** `[판독 Fig. S1–S3 · 카드 해석]`: Fig. S1 의 마지막 11 칸 이름이 **"Case F1a5000 · F1s5000 · F2a2500 · F2a500 · F2a5000 · F2s2500 · F2s5000 · F3a5000 · F3s5000 · F4a5000 · F4s5000"** — F1–F4 = 전작 조성 · a/s = 주입 순서 · 숫자 = rpm.  **F2a2500 의 V_f 평균 0.200 · σ_BC 평균 0.004** (= Fig. 4 의 이상치 0.20 · 0.00) · **F2a500 의 V_f 평균 0.426** (= 이상치 0.42) `[판독]` ⇒ **case 72 = F2a2500 · case 73 = F2a500** (case ID = Fig. S1 의 칸 순서 · 왼쪽 위 0 번부터 — 8 · 31 · 73 번이 표 · 그림과 모두 맞는다 · Table S1 은 41 행과 72 행 이름이 서로 바뀌어 인쇄됨 — §11-14) (rpm · 주입 순서 · E 102.39 = 전작 F2 값이 Table S1 과 맞음).  ⇒ **이상치 다섯 중 둘은 전작에서 이미 "막힘" · "정상 상태 아님" 으로 기록된 런** (전작 카드 §3 사).

### 3-D. 대리모형 성능 — 9 모델 × 3 출력 (Fig. 5 · Fig. S5–S7 · 그림 제목에 인쇄된 숫자 `[판독]`)

| 모델 | V_f 시험 R² | V_f CV-R² | τ_f 시험 R² | τ_f CV-R² | σ_BC 시험 R² | σ_BC CV-R² |
|---|---|---|---|---|---|---|
| Linear | 0.745 | 0.489 ± 0.295 | 0.491 | 0.392 ± 0.302 | **0.748** | **0.736 ± 0.165** ← 고름 |
| Ridge | 0.685 | 0.445 ± 0.205 | 0.494 | 0.392 ± 0.254 | 0.744 | **0.737 ± 0.161** |
| Lasso | 0.722 | **0.528 ± 0.266** | 0.516 | 0.376 ± 0.272 | 0.743 | 0.736 ± 0.163 |
| Polynomial | 0.982 | **−1.143 ± 1.338** | 0.734 | 0.174 ± 0.551 | 0.941 | 0.586 ± 0.201 |
| SVR | **0.747** | **0.521 ± 0.314** ← 고름 | 0.488 | 0.450 ± 0.281 | 0.633 | 0.670 ± 0.200 |
| KNN | **1.000** | **−0.372 ± 0.703** | 0.984 | −0.229 ± 0.337 | 0.957 | −0.232 ± 0.370 |
| Decision Tree | 0.847 | 0.244 ± 0.324 | 0.443 | 0.290 ± 0.257 | 0.720 | 0.497 ± 0.312 |
| Random Forest | 0.883 | 0.498 ± 0.227 | **0.909** | **0.468 ± 0.228** ← 고름 | 0.878 | 0.570 ± 0.143 |
| Voting (DT + RF) | 0.893 | 0.448 ± 0.227 | 0.792 | 0.457 ± 0.207 | 0.832 | 0.584 ± 0.214 |

MAE · MAPE (고른 모델 · 시험 16 점 기준 — §11-17) `[판독 Fig. 5d–f]`: **SVR (V_f) MAE 0.013 · MAPE 4.0 %** · **RF (τ_f) MAE 0.047 · MAPE 1.6 %** · **Linear (σ_BC) MAE 0.007 · MAPE 4.7 %**.
- Fig. 5a 의 Polynomial 막대 주석은 **"−1.150 ± 1.345"** 인데 Fig. S5 제목은 **"−1.143 ± 1.338"** `[판독]` — 같은 양이 두 그림에서 다르다 (§11-⑨).
- ★ **CV-R² 의 실제 크기**: 고른 모델의 CV-R² 는 **0.52 · 0.47 · 0.74** — 시험 R² (0.75 · 0.91 · 0.75 · 독립으로 보이지 않음 §11-17) 보다 낮고, **표준편차가 평균의 22–60 %** (0.314/0.521 = 60 % · 0.228/0.468 = 49 % · 0.165/0.736 = 22 %) `[카드 산술]`.  본문 *"The consistency between cross-validation and test-set performance further confirms that the models are not overfitting"* (p.11) 은 V_f · τ_f 에서 숫자와 맞지 않는다 `[카드 해석]`.
- 시험 표본 수 = **16 점** (Fig. S5–S7 점 좌표 `[판독]` · 76–78 경우의 20 % 와 맞음 `[카드 산술]`).  표본이 이만큼 작으면 시험 R² 하나는 점 하나 · 둘로 크게 흔들리고, 그 16 점이 독립으로도 보이지 않는다 (§11-17).

### 3-E. 역설계 (Fig. 7 · Table S2–S4) — 전부 `[본문]`

| 목표 | 대리모형 · 최적화기 | r_BC (µm) | E_BC (kPa) | ν_BC | CED (kJ/m³) | rpm | 주입 |
|---|---|---|---|---|---|---|---|
| σ_BC 최대 (단일) | Linear · **선형 계획** | **3.000** | **75.00** | **0.290** | **2.50** | **7000.0** | Sequential |
| τ_f 최소 (단일) | RF · **차분 진화** | 2.836 | 142.87 | 0.445 | 1.13 | 3331.1 | Simultaneous |
| V_f ≈ 0.30 (단일) | SVR · **거리 최소화** | 2.355 | 103.92 | 0.437 | 2.37 | 5356.5 | Sequential |
| 셋 동시 (다목적) | 세 모델 · **Pymoo** | 2.995 | 142.59 | 0.292 | 2.45 | 3370.5 | Sequential |

| | V_f 예측 → DEM (오차) | τ_f 예측 → DEM (오차) | σ_BC 예측 → DEM (오차) |
|---|---|---|---|
| **단일 목표** (Table S3) | 0.30 → 0.314262 (**4.54 %**) | 2.759533 → 2.697856 (**2.29 %**) | 0.256329 → 0.278510 (**7.96 %**) |
| **다목적** (Table S4) | 0.307184 → 0.303829 (**1.10 %**) | 2.796878 → 3.042601 (**8.08 %**) | 0.172660 → 0.167846 (**2.87 %**) |

- 검산 `[카드 산술]`: \|0.30 − 0.314262\|/0.314262 = 4.54 % · 0.061677/2.697856 = 2.29 % · 0.022181/0.278510 = 7.96 % · 0.003355/0.303829 = 1.10 % · 0.245723/3.042601 = 8.08 % · 0.004814/0.167846 = 2.87 % — **표의 % 는 모두 맞고, 절댓값으로 적었다**.  본문 정의 (y_pred − y_DEM)/y_DEM (p.11) 의 부호를 살리면 단일 = **−4.54 · +2.29 · −7.96 %**, 다목적 = **+1.10 · −8.08 · +2.87 %**.
- 본문 요약 (p.11) — *"Void fraction … below 5% across both"* ✓ · *"tortuosity factor is more accurately predicted under single target"* ✓ (2.29 < 8.08) · *"BC-network connectivity benefits from the multi-objective approach"* ✓ (2.87 < 7.96) — 숫자와 맞는다.  다만 **목표마다 DEM 한 번**이라 "어느 전략이 낫다" 는 **표본 하나의 비교**다 `[카드 해석]`.
- 단일 목표 셋은 **세 개의 서로 다른 DEM 런** (입력 행이 셋) 인데 Table S3 은 한 표에 나란히 놓았다 — 각 열의 DEM 결과는 **그 목표의 런에서 그 기술자 하나만** 읽은 것으로 보인다 `[카드 해석]` (표에 런 구분이 없다 · §14 `[미확인]`).
- ★ **오차 % 를 표본 산포와 견주면** `[카드 산술 · Fig. S4 판독]`: 정제 표본의 평균만 예측해도 단일 V_f ≈3.0 % · 다목적 τ_f ≈2.4 % · 다목적 σ_BC ≈1.1 % 로 대리모형 (4.54 · 8.08 · 2.87 %) 보다 작다.  대리모형이 분명히 나은 것은 단일 τ_f (2.29 대 ≈15.5 %) 와 단일 σ_BC (7.96 대 ≈40 %) 다.  또 τ_f 최소화의 DEM 값 2.698 은 이미 있던 표본 (2.51 · 2.6x · Fig. 4c) 보다 낮지 않다 ⇒ "1–8 %" 를 그대로 성능으로 읽지 않는다.
- Pymoo 의 알고리즘 (NSGA-II 등) · 파레토 앞면에서 점 하나를 고른 규칙 · 목적 가중 = **본문에 없다** `[미확인]`.

### 3-F. ★ 전작 11 경우로 기술자 정의를 역산 (이 카드의 대조 · 전작 카드 §3 바 · 아 와)

Fig. S1–S3 의 마지막 11 칸 (전작 경우) 에 인쇄된 평균 `[판독]` 을 전작 카드의 값과 나란히 놓았다.

| 경우 | 이 논문 V_f | 전작 Fig. 6 φ (GeoDict 인쇄값) | 전작 카드 ε = D_eff·τ 역산 | 이 논문 τ_f | 전작 Table 2 τ | 이 논문 σ_BC | 전작 σ_e / 10 S m⁻¹ |
|---|---|---|---|---|---|---|---|
| F1 순차 5000 | 0.326 | 0.276 | 0.327 | 2.952 | 2.949 | 0.152 | 0.1541 |
| F2 순차 5000 | 0.317 | 0.266 | 0.317 | 3.024 | 3.020 | 0.159 | 0.1615 |
| F3 순차 5000 | 0.308 | 0.256 | 0.310 | 3.106 | 3.102 | 0.170 | 0.1726 |
| F4 순차 5000 | 0.273 | 0.218 | 0.276 | 3.461 | 3.450 | 0.200 | 0.2037 |
| F1 동시 5000 | ≈ 0.33 (숫자 일부 가림) | 0.282 | — | 2.910 | 2.907 | 0.152 | 0.1547 |
| F2 동시 5000 | ≈ 0.325 | 0.274 | — | 2.970 | 2.967 | 0.161 | 0.1635 |
| F3 동시 5000 | ≈ 0.31 | 0.261 | — | 3.063 | 3.059 | 0.170 | 0.1728 |
| F4 동시 5000 | 0.279 | 0.224 | — | 3.396 | 3.388 | 0.202 | 0.2053 |

- **τ_f** = 전작 GeoDict 굴곡도와 **0.003–0.011 안** `[카드 산술]` — 같은 양 (평균 구간 차이만큼 다르다 `[카드 해석]`).
- ★ **σ_BC** = 전작 σ_e 를 σ_BC 상 전도도 10 S m⁻¹ 로 나눈 값과 **0.002–0.004 안** `[카드 산술]` ⇒ **"effective BC-network connectivity" = BC 망의 정규화 유효 전도도 (formation factor, σ_eff/σ_BC)** 로 읽는 것이 가장 그럴듯하다 `[카드 해석]`.  논문은 이 정의를 적지 않았다 (§14).  그림 라벨이 "Effective Conductivity" 인 것 (Fig. 4a · 8) 과도 맞는다.
- ★ **V_f** = 전작 Fig. 6 의 인쇄 기공률보다 **+0.050 · +0.051 · +0.052 · +0.055** 높고 (순차 F1–F4) `[카드 산술]`, 전작 카드가 *"D_eff/D₀ = ε/τ 로 역산하면 0.327 / 0.317 / 0.310 / 0.276"* 이라 적은 값과 **0.000–0.003 안** 이다.  ⇒ 전작 카드 §10 (B)-5 가 남긴 *"전작 안에서 기공률 관례가 둘"* 문제에서, **이 논문은 높은 쪽 관례 (GeoDict 확산 경로와 맞는 쪽) 를 썼다** `[카드 해석]`.  본문은 *"following the definition of porosity used in the previous study"* (p.4) 라고만 적어 어느 쪽인지 밝히지 않는다.
- ⇒ 이 대조로 **전작 카드에 보탤 것**: CED = 1.5 kJ/m³ (전작 카드는 SI 미열람으로 n/a) · 기공률 관례 판정 근거.  **전작 카드는 고치지 않았다** — 보고로 남긴다 (§11-16).

### 3-G. 입력 통계 (Fig. 3 · p.6–7) — `[본문]` 과 `[판독]`

- Spearman ρ **[−0.21, 0.21]** · 평균 \|ρ\| **0.113** `[본문 p.6]`.  그림 칸 값 `[판독 Fig. 3]`: 주입–CED −0.10 · 주입–rpm 0.15 · 주입–r −0.08 · 주입–E −0.02 · 주입–ν −0.21 · CED–rpm −0.01 · CED–r 0.06 · CED–E 0.09 · CED–ν −0.17 · rpm–r 0.04 · rpm–E −0.15 · rpm–ν 0.12 · r–E −0.08 · r–ν 0.21 · E–ν −0.21.
- PCA 설명 분산 **23.3 · 20.8 · 17.8 · 15.0 · 13.6 · 9.6 %** · 누적 **61.8 % (셋) · 90.4 % (다섯)** `[본문 p.6–7]` (합 100.1 % · 반올림 `[카드 산술]`).
- ⚠ Fig. 4a 의 입력–입력 칸 (주입–CED −0.11 · 주입–rpm 0.17 · 주입–ν −0.20 · r–ν 0.20 …) 은 Fig. 3 의 Spearman 값과 **조금씩 다르다** `[판독]` — Fig. 4a 의 상관 종류 (Pearson?) 가 적혀 있지 않다 (§14).

### 3-H. 입력–출력 상관 (Fig. 4a · 출력 이름이 "Porosity" · "Effective Conductivity") `[판독]`

| | 주입 | CED | rpm | r | E | ν |
|---|---|---|---|---|---|---|
| Porosity | 0.07 | −0.19 | −0.08 | **−0.40** | **0.53** | −0.02 |
| Solid density | −0.09 | 0.07 | −0.05 | 0.23 | −0.28 | 0.08 |
| BC mass ratio | −0.04 | 0.04 | −0.10 | −0.09 | 0.02 | −0.10 |
| Tortuosity | −0.08 | 0.23 | 0.04 | −0.06 | **−0.58** | −0.14 |
| Eff. conductivity | 0.02 | 0.28 | 0.31 | 0.24 | **−0.57** | −0.14 |

출력–출력: Porosity–Solid density **−0.87** · Porosity–BC mass ratio **0.63** · Porosity–Tortuosity **−0.87** · Porosity–Conductivity −0.35 · Solid density–BC mass ratio −0.86 · Solid density–Tortuosity 0.75 · BC mass ratio–Tortuosity −0.49 · BC mass ratio–Conductivity 0.34 · Tortuosity–Conductivity 0.36 `[판독]`.
- ⚠ **V_f–τ_f 도 −0.87 로 V_f–solid density (−0.87) 와 같다** — 저자 기준 (\|r\| > 0.8 이면 중복 · p.8) 을 그대로 대면 τ_f 도 빠져야 하는데 목표로 남겼다 ⇒ "세 목표 동시" 를 독립 목표 셋으로 읽지 않는다 `[카드 해석]`.
- ⚠ **기공률이 높을수록 굴곡도가 낮다 (−0.87)** — 기공 경로 굴곡도로 보면 자연스럽다.  그런데 **굴곡도 ↔ 전도도 +0.36** 은 *"굴곡도는 이온 수송 · BC 연결도는 전자 수송"* (p.8) 이라는 두 망이 서로 다른 상 (기공 대 BC) 이라는 뜻으로 읽힌다 `[카드 해석]`.
- ⚠ 이 상관은 **이상치를 뺐는지 밝히지 않았다**.  그러나 Fig. S4 의 'Tortuosity Factor vs BC Young's Modulus' 칸에서 **이상치가 아닌 점만으로도 E 가 오를수록 τ_f 가 뚜렷이 내려간다** (E ≈ 150 → τ_f ≈ 2.8 · E ≈ 75 → τ_f ≈ 3.5) `[판독]` ⇒ τ_f–E −0.58 은 몇 점이 만든 것이 아니다.  그래서 **SHAP 에서 τ_f 의 E 기여가 ≈ 0 인 것 (Fig. 6b) 이 더 날카로운 어긋남**이 된다 (§5-3).

### 3-I. 시계열 보강 (Fig. 8 · 그림 안 숫자 `[판독]`)

| 출력 | A1 (목표 앞부분만) | A2 (셋 앞부분) | A3 (목표 앞부분 + 입력) | A4 (셋 앞부분 + 입력) |
|---|---|---|---|---|
| V_f — R² / RMSE / MAE | 0.265 / 0.0376 / 0.0273 | **0.776** / 0.0207 / 0.0160 | 0.450 / 0.0325 / 0.0230 | 0.772 / 0.0209 / 0.0161 |
| τ_f | 0.489 / 0.2735 / 0.1944 | 0.789 / 0.1756 / 0.1360 | **0.597** / 0.2428 / 0.1730 | **0.810** / 0.1668 / 0.1264 |
| σ_BC | 0.792 / 0.0174 / 0.0144 | 0.933 / 0.0099 / 0.0076 | 0.796 / 0.0173 / 0.0141 | **0.939** / 0.0094 / 0.0072 |

- 모델 = **Ridge** · 특성 = 앞부분의 **기울기 · 최소 · 최대 · 평균** `[본문 p.6]` · **이 부분은 이상치를 빼지 않았다** (*"all cases were included"* p.6) ⇒ Fig. 5 의 R² 와 **표본 · 분산이 달라 나란히 비교할 수 없다** `[카드 해석]`.
- ⚠ 본문 p.12 *"(A3) … void fraction and tortuosity factor remains limited, with R² values still below 0.5"* — **τ_f 의 A3 는 0.597** 로 0.5 위다 (§11-④).
- ⚠ **"앞부분" 의 길이 (몇 걸음 · 몇 기록점) 가 어디에도 없다** `[미확인]`.  QSS 평균 구간 (31–70 M) 과 겹치면 A2 · A4 의 높은 R² 는 정보 누수일 수 있다 — 판정 불가 (§11-⑥).
- 이 시계열 모델은 **입력 + 짧은 DEM 이 있어야** 쓸 수 있어 역설계에 바로 못 쓴다고 저자가 스스로 적었다 (p.12).

---

## 4. 방법 ★

### 4-1. DEM (전작 그대로 · 본문 p.3–4)
- **LIGGGHTS** [45] · 접촉 = **Hertz 충돌 + SJKR (Simplified Johnson–Kendall–Roberts) 점착** · 법선 · 접선 힘 · 마찰 · 점착 (p.3–4).  벽 = 강체 경계 · 입자–벽도 같은 접촉 틀 (p.4).
- 기하 = **트윈스크류 압출기 + 재순환 회로** (투입부 · 압출 통로 · 다이 출구 · Fig. 1).  경계 = 투입구 입자 삽입 · 출구에 정한 압출 속도 (p.4).
- 밀도 · 마찰 계수 등 **나머지 값은 전작의 "검증된" 모델에서 그대로 고정** (p.4) — 수치는 이 논문에 **없다** (전작 카드 §4 참고 · 전작도 일부는 SI 로 넘김).
- AM 입자 반지름 **5 µm** (p.4 *"set smaller than that of the AM particles (5 μm)"* — 전작 Fig. 2 의 R_AM = 5 µm 와 같다).  **입자 수 · 상자 크기 · AM 영률은 이 논문에 없다** `[미확인]` (전작: 463,200 개 · AM E 123.9 MPa 축척값 — 전작 카드 §3 나 · 다).
- BC 입자 반지름을 줄이면 입자 수가 늘어 계산비가 는다 (p.4) — r_BC 를 변수로 둔 대가.
- 동영상 = *"case 1_3k_239"* (p.4) — Fig. S1 칸 이름 꼴로 보면 **동시 주입 (1) · 3000 rpm (3k) · 일련번호 239** `[카드 해석]` · 그 칸의 V_f 평균 **0.345** `[판독 Fig. S1]`.

### 4-2. 표본 설계 (§2.2 · p.4–6)
- **LHS** (McKay 1979 [47]): 각 입력 범위를 확률이 같은 칸으로 나눠 칸마다 정확히 한 번 (p.4–5).  주입 순서 (두 값) 는 **sliced LHS** 로 두 쪽 수를 맞춤 (p.4).
- 점검: Spearman · 산점도 행렬 · 주변 분포 · PCA (p.5–7 · Fig. 3).  *"lack of correlation does not imply strict statistical independence"* 라 상관은 **지표로만** 썼다 (p.5).

### 4-3. 데이터셋 (§2.3 · p.5)
- 두 데이터셋: **(i) 입력 6 + QSS 기술자 3** (81 경우) · **(ii) 입력 + 시계열** (p.5).
- QSS = **마지막 40 기록점 평균** (p.5) · 이상치 = 출력마다 IQR (p.5).

### 4-4. 대리모형 (§2.4–2.5 · p.5)
- 후보: Ridge · Lasso · Polynomial · SVR · KNN · Decision Tree · RF · Voting (§2.4 목록 = **8 종**) — §2.5 와 SI 는 **"nine"** 이고 SI 그림에 **Linear** 가 하나 더 있다 (§11-③).
- scikit-learn [50] · **격자 탐색 CV 로 하이퍼파라미터** · **80/20 나눔** · 학습 쪽에서 **여섯 겹 CV** · 지표 = R² · CV-R² · MAE · MAPE (p.5).  격자 값 · 고른 하이퍼파라미터 · 난수 시드 · 특성 스케일링 = **없다** `[미확인]`.
- 고름 규칙 = *"best cross-validated performance"* (p.10) · 결과 = SVR (V_f) · RF (τ_f) · Linear (σ_BC).

### 4-5. SHAP (§2.6 · p.5–6)
- 나무 모델 = **TreeExplainer** (정확한 SHAP) · 그 밖 (SVR · 선형) = **KernelExplainer** + **k-means 배경 집합** (p.6).
- 전처리 파이프라인 안의 모델은 **변환된 특성 공간**에서 SHAP 을 셈 (p.6) ⇒ Fig. 6 가로축 크기 (V_f 에서 ±0.24) 는 V_f 의 원 단위 (정제 데이터 범위 ≈ 0.25–0.39 · Fig. 4b) 로 읽을 수 없다 — **목표도 표준화했을 가능성** `[카드 해석 · 미확인]`.

### 4-6. 역설계 (§2.7 · p.6 · Fig. 7a)
- 목표 넷: σ_BC 최대 · τ_f 최소 · V_f = 0.30 · 셋 동시 (p.6).  최적화기는 대리모형 꼴에 맞춰: SVR → **거리 최소화** · RF → **차분 진화** · Linear → **선형 계획** · 셋 동시 → **Pymoo** [51] (Fig. 7a).
- 최적점을 **원 DEM 으로 다시 돌려** 상대 오차 (y_pred − y_DEM)/y_DEM 를 잰다 (p.11).

### 4-7. 시계열 보강 (§2.8 · p.6 · Fig. 2a)
- Ridge [52] (*"robustness for small datasets … correlated features"*) · 입력 구성 A1–A4 (Fig. 2a) · 특성 = 앞부분의 기울기 · 최소 · 최대 · 평균 · 목표 = 마지막 40 점 평균 (Fig. 2a 의 ȳ_Last40).

### 4-8. 입자 처리 판정 (DEM 판 "무질서 처리")

| 축 | 이 논문 | 판정 |
|---|---|---|
| 형상 | 구 두 종 (AM · BC) | sphere-only |
| PSD | 종마다 한 값 (r_BC 는 경우마다 다른 한 값) | 단분산 × 2 |
| 소성 · 큰 변형 | **없음** — BC 의 용융 상태를 **점착 (SJKR · CED)** 로 흉내 (p.4) | 순탄성 + 점착 |
| 섬유 (탄소나노섬유) | **DEM 물체 아님** — Halpin–Tsai 로 E_BC · ν_BC 에만 들어감 (p.4) | 균질화 |
| 강성 | 전작 관례 (E 축척) · 회전수도 축척 | 앵커 없음 (비교용) |
| 시드 · 반복 | **언급 없음** — 경우마다 런 하나 | 반복 0 |
| 차원 | 3D (실기 형상 · Fig. 1 · 동영상) · 2D ↔ 3D 말 없음 | 3D |

---

## 5. 절별 결과

### 5-1. §3.1.1 입력 표본 (p.6–7 · Fig. 3)
산점도에 뚜렷한 단조 관계가 없고 칸을 고르게 채운다 · 주변 분포가 경계에 몰리지 않는다 · 전작 경우 때문에 생긴 몇 점은 *"다양성을 위해"* 이 단계에서 남긴다 · Spearman · PCA 로 다중공선성이 작다고 판단 `[본문]`.

### 5-2. §3.1.2 입력–출력 (p.7–9 · Fig. 2b · Fig. 4 · Fig. S1–S4)
- 시계열은 DEM 의 이산성 때문에 국소 요동이 크지만 (*"Instantaneous values reflect local particle configurations … do not directly represent the global state"* p.8), 모두 준정상으로 수렴한다고 본다 · BC 질량 분율이 주입값 **0.45** 로 가는 것을 섞임의 증거로 든다 (p.8).
- Fig. 2b 대표 네 경우 V_f 평균 · 표준편차 **0.338 ± 0.009 · 0.351 ± 0.008 · 0.347 ± 0.007 · 0.264 ± 0.014** `[판독 · 그림 안 숫자]` — 네 경우 모두 ≈ 1–2 × 10⁷ 걸음에서 0.40 언저리 → 0.21–0.31 바닥 → 감쇠 진동 `[판독]`.  회색 띠 = 3×10⁷–7×10⁷ 걸음 `[판독]`.
- solid density 는 V_f 와 \|r\| > 0.8 이라 목표에서 뺐고 (p.8 · Fig. 4a 는 −0.87), **BC 질량 분율은 입력과 상관이 약해 목표에서 뺐지만 수송 기술자의 "숨은 상태 변수"** 라 SHAP 으로 보겠다고 적었다 (p.9) — **그 SHAP 결과는 본문 · SI 어디에도 없다** (§11-⑧).
- BC 0.45 질량 분율이 높은 이유 = 건식 혼합 효율 · 필라멘트의 감기 · 보관 강도 · 인쇄성 (p.9).

### 5-3. §3.2–3.3 대리모형과 SHAP (p.9–11 · Fig. 5–6)
- 결과 표는 §3-D.  본문 서술 (*"tree-based ensemble models demonstrate better predictive performance … RF and Voting Regressor consistently achieve higher CV-R² values across all outputs … Linear models … lower performance, suggesting … highly nonlinear"* p.9) 은 **σ_BC 에서 반대** (선형 셋이 CV-R² 0.736–0.737 로 가장 높고 결국 선형을 골랐다).
- SHAP (Fig. 6 · `[판독]`):
  - **V_f (SVR)**: E_BC 가 −0.23 … +0.24 로 가장 넓다 · **E 높음 → V_f 높음** · 주입 순서 두 무리 (−0.02 · +0.04) · r_BC 작은 폭 (높을수록 음) · ν · rpm · CED ≈ 0.
  - **τ_f (RF)**: CED 가 **+0.21 … +0.38 에만** 있다 · ν ≈ −0.06 덩어리 · r_BC −0.03 … +0.09 (높을수록 음) · 주입 순서 두 무리 (≈ −0.005 · +0.03) · rpm 대부분 0 근처 · **E ≈ 0**.
  - **σ_BC (Linear)**: E_BC 가 −0.25 … +0.24 · **E 높음 → σ_BC 낮음** · 주입 순서 −0.08 · +0.04 · r · rpm 작은 폭 (높을수록 양) · ν · CED ≈ 0.  ⚠ ν · CED 의 색 방향 (ν 높음 → + · CED 높음 → −) 이 **같은 선형 모델의 최적점 (ν 최소 0.290 · CED 최대 2.50 · Table S2) 과 반대**이고 Fig. 4a 상관 (CED +0.28 · ν −0.14) 과도 반대다 `[판독]` ⇒ Fig. 6c 를 "CED · ν 는 σ_BC 에 영향 없음" 의 근거로 쓰지 않는다 `[카드 해석]`.
- 본문 해석 (p.11): *"Young modulus … most influential … void fraction and … BC-network connectivity, while cohesion energy density … dominant effect on tortuosity factor.  Notably, the process-related inputs such as injection sequences and rotation speed show a consistent impact across all three outputs"*.
  - E → V_f · σ_BC ✓ (Fig. 6 · 전작의 *"E_BC ↓ → 기공률 ↓ · σ_e ↑"* 와 방향이 같다).
  - **"rotation speed shows a consistent impact" ✗** — 세 그림 모두 rpm 의 SHAP 은 0 근처 (τ_f 의 한 점 −0.06 만 예외) `[판독]`.
  - **τ_f 의 CED ⚠** — 모든 점이 양 (+0.21 … +0.38) 쪽에 있고 색 (값 높낮이) 이 섞여 있다.  배경 평균을 0 으로 잡는 보통의 SHAP 요약도라면 한 특성의 SHAP 은 0 양쪽에 퍼진다 ⇒ 이 그림은 **설명 대상과 배경 집합이 달랐거나 (예: 시험 집합 vs 학습 배경), 기준값이 달리 잡힌 것** 일 수 있다 `[카드 해석]`.  ⇒ "CED 가 τ_f 를 지배한다" 는 결론은 **값에 따른 변화가 아니라 한쪽으로 쏠린 오프셋**에 기대고 있다.
  - **τ_f 의 E ≈ 0 ⚠** — Fig. 4a 의 Tortuosity–E 상관 **−0.58** (입력 중 가장 큼) 과 어긋난다.  Fig. S4 에서 이상치 아닌 점만으로도 τ_f 가 E 에 따라 뚜렷이 내려가므로 (§3-H) 이상치 탓은 아니다.  RF 가 E 대신 다른 입력을 썼다고 보기도 어렵다 (입력끼리 상관 \|ρ\| ≤ 0.21 · Fig. 3) ⇒ **SHAP 계산 (설명 대상 · 배경 집합 · 변환 공간) 쪽 문제일 가능성이 가장 크다** `[카드 해석]` — 원문으로 확정할 수는 없다.

### 5-4. §3.4 역설계 (p.11 · Fig. 7 · Table S2–S4)
- 결과는 §3-E.  *"particularly within the output range of primary interest"* (p.11) 라는 단서를 달았다.
- ★ **σ_BC 단일 목표 = 상자 꼭짓점**: 선형 모델 + 선형 계획이면 최적점이 꼭짓점에 가는 것은 당연하다 `[카드 해석]` · 그 점의 DEM 값 0.2785 는 **IQR 상한 (≈ 0.23) 과 이상치 0.24 · 0.27 위** `[판독 Fig. 4d]` — 같은 필터를 다시 대면 **이 검증 런 자체가 이상치**가 된다.

### 5-5. §3.5 시계열 보강 (p.11–12 · Fig. 8)
- 결과는 §3-I.  A1 은 부족 · A3 는 나아지나 제한적 · **A2 (셋의 앞부분) 가 크게 좋아짐 = 기술자들의 진화가 서로 묶여 있다** · A4 는 섞인 효과 (특성 수 대비 표본이 적어 분산이 늘었을 것) (p.12).
- 쓰임 (p.12): *"partial simulation data can effectively substitute long-duration DEM simulations"* · 역설계에는 못 쓰지만 **DEM 실행 시간을 줄여 더 큰 데이터셋**을 만들고 **실험 대비 보정**을 빠르게 할 수 있다.

### 5-6. §4 결론 · 한계 (p.12–13)
- QSS 기술자로 입력 → 미세구조 지도를 만들었다 · 부피 평균 기술자라 **거시 압출 · 인쇄 모델에 국소 기술자로 넣는 다리** 가 될 수 있다 (p.13).
- 한계 (p.13): *"most reliable within the sampled parameter space … may decrease when applied to unseen operating conditions, abnormal flow regimes, or substantially different material systems"* → 조성 변수 추가 · DEM 과 **실험** 데이터 확대 · 물리 제약 학습 [54] 을 앞으로의 일로.
- ARTISTIC 의 습식 공정 모델 **"over a hundred models"** 라이브러리에 건식 대리모형을 보탠다 (p.13).

---

## 6. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1 | 전체 사슬 모식 — LHS 3D 산점 (축 E 70–150 · r 1.6–3.0 · CED 1.0–2.4) → 압출기 DEM (재순환 회로) → 출구 국소 스냅샷 (긴 원통 미세구조 · 큰 파랑 · 작은 빨강 구) → 데이터셋 → 대리모형 · 최적화기 → 예측 입력으로 DEM 재실행 → 비교.  *"~ Weeks"* vs *"~ Seconds"* · ⚠ 대리모형 상자에 **신경망 그림**이 있지만 실제 모델에 신경망은 없다 | 우리 LHS → ML 인계 흐름도의 본보기 · 마지막 "DEM 재실행 비교" 고리를 우리도 넣는다 |
| 2a | 시계열 네 방식 A1–A4 (y_Early 의 조합 + 입력) → Ridge → ȳ_Last40 (P1 · P2 · P3 = 세 기술자) | 짧은 DEM 앞부분으로 긴 DEM 끝값을 맞히는 입력 구성표 |
| 2b | 대표 네 경우의 V_f 시계열 (1–7 ×10⁷ 걸음) · 평균 ± 표준편차 0.338 ± 0.009 · 0.351 ± 0.008 · 0.347 ± 0.007 · 0.264 ± 0.014 · 회색 띠 3–7 ×10⁷ · 각 칸에 입력 넷 레이더 그림 | 준정상 판정을 그림 하나로 보여 주는 꼴 (평균선 + 평균 구간 띠 + 입력 레이더) |
| 3 | 81 경우 입력 산점도 행렬 · 주변 분포 · Spearman 칸 (−0.21 … 0.21) | LHS 점검 표준 그림 · 전작 경우가 상자 밖 (rpm ≈ 500 · 2500) 에 있는 것이 이 그림에서 보인다 |
| 4a | 입력–입력 · 입력–출력 · 출력–출력 상관 삼각 (출력 이름 Porosity · Effective Conductivity) | 목표 줄이기 (solid density 제외) 의 근거 — 같은 기준이면 τ_f (−0.87) 도 빠져야 한다 (§3-H) · 상관 종류 미기재 주의 |
| 4b–d | 출력 셋의 분포와 IQR 경계 · 이상치 값 (V_f 5 · τ_f 3 · σ_BC 3) | 출력마다 IQR — 우리 이상치 정책 후보 · 단, 최적점이 경계 밖으로 나가는 문제 (§5-4) |
| 5a–c | 9 모델 × 3 출력의 시험 R² (막대) · CV-R² (빗금 막대 + 표준편차) · 고른 모델 색칠 | ★ 시험 R² 와 CV-R² 를 나란히 놓는 보고 꼴 — Polynomial · KNN 의 시험 R² 0.98–1.00 이 CV 에서 음수로 무너지는 것이 한눈에 보인다 |
| 5d–f | 고른 모델 (SVR · RF · Linear) 의 예측 대 참값 (시험) · 색 = 절대 오차 | 시험 점 16 개 — 작을 뿐 아니라 독립으로 보이지 않는다 (§11-17) |
| 6 | SHAP 요약도 셋 (V_f · τ_f · σ_BC) | E_BC → V_f (+) · σ_BC (−) 방향은 전작과 같다 · τ_f 의 CED 오프셋 · rpm ≈ 0 은 본문 해석과 어긋난다 · σ_BC 의 ν · CED 부호는 같은 선형 모델의 최적점과 반대 (§5-3) |
| 7a | 대리모형 ↔ 최적화기 짝 (SVR–거리 최소화 · RF–차분 진화 · Linear–선형 계획 · 셋–Pymoo) | 모델 꼴에 맞춘 최적화기 고르기 |
| 7b | 단일 · 다목적의 상대 오차 막대 (4.54 · 1.10 · 2.29 · 8.08 · 7.96 · 2.87 %) | DEM 재검증 오차 보고 꼴 · 표본 하나씩이라 막대 사이 비교는 약하다 |
| 8a–l | A1–A4 × 세 기술자의 예측 대 참값 + R² · RMSE · MAE (§3-I) | ★ 시계열 보강의 효과 크기 · "앞부분 길이" 미기재 주의 |
| S1 | 81 경우 V_f 시계열 9×9 칸 (칸마다 평균 · 표준편차 · 레이더 · 평균 구간 띠) · 칸 이름 = 주입 (0/1) _ rpm (3k–6k) _ 번호, 전작 11 칸 = F1a5000 … F4s5000 | ★ 준정상이 아닌 경우를 눈으로 고르는 자료 — 1 억 걸음 런의 띠 · 인쇄 평균이 30–70 M 에 고정돼 QSS 값과 다름 (그림 주석 문제 · §11-⑦) · 전작 경우 값 대조 (§3-F) |
| S2 | 81 경우 τ_f 시계열 (같은 꼴) | 전작 τ 와 0.003–0.011 안 (§3-F) |
| S3 | 81 경우 σ_BC 시계열 (같은 꼴) | σ_BC = σ_e/10 S m⁻¹ 역산 근거 (§3-F) |
| S4 | 입력 6 × 출력 3 산점도 18 칸 · IQR 이상치를 case ID 로 표시 | 이상치가 입력 공간 어디에 있는지 — 전작 경우 (rpm 500 · 2500) 와 E 낮은 쪽 |
| S5 | V_f — 9 모델 예측 대 참값 (제목에 MAE · 시험 R² · MAPE · CV-R²) | §3-D 표의 원자료 |
| S6 | τ_f — 같은 꼴 | §3-D |
| S7 | σ_BC — 같은 꼴 | §3-D |
| Table 1 | 여섯 입력의 범위 | §3-A |
| Table S1 | 이상치 다섯 경우의 입력 · ⚠ 포아송비 열이 영률 열과 같은 숫자 (96.88 · 91.88 · 102.39 · 75.62 · 102.39) | §11-① |
| Table S2 | 역설계 입력 넷 | §3-E |
| Table S3 | 단일 목표 예측 · DEM · 상대 오차 | §3-E |
| Table S4 | 다목적 예측 · DEM · 상대 오차 | §3-E |

### 6-C. SI 동영상 (정지 화면 4 장만 보았다)
| 장면 | 보인 것 `[판독]` |
|---|---|
| `vid_S1_t01s.png` (1 s) | 두 투입구 (위 · 아래 스크루 통) 근처에 파랑 · 빨강 입자 · 원뿔 압출관 앞쪽만 차고 재순환 관은 빔 |
| `vid_S1_t08s.png` (8 s) | 원뿔 압출관과 재순환 관 전체가 빨강 우세 혼합물로 참 · 투입부에 파랑 덩어리 |
| `vid_S1_t15s.png` · `vid_S1_t22s.png` | 8 s 와 거의 같다 (관 전체 충전 · 회로 가동) |
- 화면에 **색 범례 · 시간 눈금 · 걸음 수가 없다** — 파랑 = AM · 빨강 = BC 는 Fig. 1 미세구조 그림 (큰 파랑 · 작은 빨강) 에서 미룬 것 `[카드 해석]`.  동영상 시간 (23.32 s) 과 시뮬레이션 걸음의 대응은 `[미확인]`.

---

## 7. Post-processing ★

- **GeoDict** [46] 로 출구 국소 영역 (Fig. 1 의 빨간 네모 · *"selected representative region"*) 의 다섯 성질을 1 백만 걸음마다 (p.4).  복셀 크기 · 영역 크기 · 경계 조건 · 상 전도도 = **이 논문에 없다** `[미확인]` (전작: σ_BC 10 · σ_AM 0.001 S m⁻¹).
- **V_f** — p.4 *"proportion of void space"* · p.7 *"ratio between the voxelized particle volume and the total volume"* (서로 반대 · §11-②).
- **τ_f** — *"geometric complexity of pore-phase pathways"* (p.4) · 이온 수송과 관련 (p.8).
- **σ_BC** — *"degree of connected electronically conductive pathways formed by BC particles … structural proxy for electron transport capability, rather than a directly measured electronic conductivity"* (p.4).  ⇒ §3-F 의 역산으로 보면 **GeoDict 전도도 해석의 정규화 값** `[카드 해석]`.
- **QSS** = 마지막 40 점 평균 · **이상치** = IQR · **시계열 특성** = 기울기 · 최소 · 최대 · 평균.
- **SHAP** = TreeExplainer / KernelExplainer (k-means 배경).
- **역설계 검증** = 상대 오차 (절댓값으로 보고).

---

## 8. 우리 계획 대비 — 자세한 분석 (무엇을 주나 · 못 주나) ★

> 공개 저장소라 우리 내부 계산값 · 보정값은 적지 않는다.  아래는 **계획의 자리 이름**과 **방법의 대응**만.

### 8-1. 항목별 같은 점 · 다른 점

| 항목 | 이 논문 | 우리 (DEM + MPM 압밀 · LHS → ML 인계) | 차이 · 왜 |
|---|---|---|---|
| 공정 | 고온 용융 트윈스크류 압출 + 재순환 → 필라멘트 | 상온 가압 · 탈압 (복합 양극) | ⛔ 절대값 전이 금지 · 꼴만 옮긴다 |
| 재료 | AM (화학식 없음) + BC (바인더 + 탄소나노섬유 응집체 · 용융) | NCM + LPSCl (+ 도전재 · 바인더) | 무른 상이 **녹은 고분자 vs 소성 세라믹** — 점착으로 흉내 낸 유동과 소성은 다르다 |
| 코드 | LIGGGHTS | LIGGGHTS (DEM) | 입력 관용구는 같다 |
| 표본 설계 | sliced LHS 70 + 옛 경우 11 (상자 밖) | LHS | ★ **옛 경우를 섞으면 상자 밖 점이 생기고, 그것이 이상치 후보가 된다** — 우리는 옛 런을 별도 검증용으로 떼어 둔다 |
| 기술자 | 국소 V_f · τ_f · σ_BC (GeoDict) | 기공률 · 피복 · 수송 기술자 | 정의를 먼저 적는다 (이 논문은 V_f 정의를 두 번 반대로 적었다) |
| QSS 정의 | 마지막 40 기록점 평균 (Fig. S1–S3 의 띠 · 인쇄 평균은 30–70 M · 학습 값은 마지막 40 점) | 압력 단계별 · 탈압 뒤 값 | 우리는 "평균 구간을 결과 전에 적는다" (단계 0) |
| 이상치 | 출력마다 IQR 1.5 배 | — | ★ 출력마다 따로 거르면 **출력마다 학습 표본이 다르다** · 최적점이 경계 밖으로 나가면 그 검증은 외삽 검증 |
| 나눔 · 검증 | 80/20 단일 나눔 · 6 겹 CV · 시험 16 점 (독립으로 보이지 않음 · §11-17) | — | ★ 디자인 공간 holdout · 반복 CV · 기준선 (평균 예측) 을 넣는다 |
| 해석 | SHAP | — | SHAP 은 상관 (Fig. 4a) · 부분 의존과 대조해 쓴다 (이 논문은 τ_f–E 와 σ_BC 의 ν · CED 부호에서 어긋났다) |
| 역설계 검증 | 목표마다 DEM 1 런 · 상대 오차 | — | ★ 시드 반복 · 상자 안쪽 최적점 제약 · 같은 이상치 필터 재적용 |
| 시계열 보강 | 앞부분 통계 + 입력 → Ridge | — | ★ "앞부분 길이" 와 QSS 구간이 겹치지 않게 적어 둔다 |

### 8-2. 계획의 자리마다 주는 것 / 못 주는 것

| 자리 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (기공 연산자 · 판정 기준을 결과 전에) | ★ QSS = 마지막 N 점 평균 · 출력별 IQR 를 **미리 적어 두는 규칙**의 실례 — 단, 그림 주석 (Fig. S1–S3 의 띠 · 인쇄 평균) 은 다른 구간 (30–70 M) 을 써서 읽는 사람이 헷갈린다 (학습 데이터는 규칙대로) | 기공 정의 자체 (이 논문 정의는 흐리다) |
| 단계 4–5 (3D 순수 SE · 복합 가압) | 없음 — 가압 계산이 아니다 | 항복 · 소성 · 압력 축 |
| 단계 6 (탈압) | 없음 | 되돌아옴 |
| 단계 7 (형상 · 수송) | 복셀 기공 · 굴곡도 · 전자망 연결도 (정규화 전도도로 보이는 양) 세 기술자의 묶음 | 이온 전도 · 계면 저항 · 열 |
| 후보 D0 (지금의 DEM) | "DEM 으로 데이터를 만들고 ML 로 넓힌다" 는 쓰임 — 우리 D0 위에 얹을 층 | D0 의 한계 (점접촉 · 강체 구) 해결은 아님 |
| 후보 C · C′ (큰 변형 · 탄소성 접촉 DEM) | 없음 — Hertz + SJKR 만 | |
| 후보 M0 (균질화 압밀) | 결론의 *"부피 평균 기술자를 거시 모델에 국소 기술자로"* (p.13) — 대리모형을 거시 모델의 입력 다리로 쓰는 발상 | 압밀 구성식 |
| U0–U6 · R1–R7 | 없음 | |
| 결과 전 대조 항목 | 대리모형 최적점을 DEM 으로 다시 돌려 오차를 재는 **고리** | 실험 대조 (이 논문은 실험 대조 0) |
| 흐름 밖: LHS → ML 인계 | ★ 사슬 전체 (§9) | |

---

### 8-3. 그 사슬을 우리에게 붙이려면 — 선결조건 (수준 비교 뒤 보탬)

**① 그들 쪽 — 이 논문만으로는 DEM 재현이 안 된다.**  자료는 요청 시 (p.13) · 코드 문장 없음 · 하이퍼파라미터 · 시드 · 스케일링 · "앞부분" 길이 · Pymoo 알고리즘이 없다 (§14).  게다가 DEM 고정값은 전작으로 넘겼고 전작도 일부를 SI 로 넘겼다.  ⇒ **DEM 재현은 불가능하다.  다만 대리모형 층은 다시 계산할 수 있다** — Fig. S4 (81 경우 · 입력 6 × 출력 3) 의 점을 읽으면 81 행 표가 복원되고, 그 표로 Fig. 4a 의 입력–출력 상관과 IQR 경계가 다시 나온다 `[판독 · 카드 산술]`.

**② 우리 쪽 — 학습 타깃의 정의부터 고정한다.**  이 논문은 V_f 정의를 두 곳에서 반대로 적었고 (§11-2), 같은 그룹 전작 안에서 기공률 관례가 둘이었다 (§3-F).  대리모형은 **타깃 정의의 흔들림까지 그대로 배운다** ⇒ LHS 를 돌리기 전에 ⓐ 기공 · 수송 기술자의 정의 ⓑ 평균 구간 ⓒ 이상치 규칙 ⓓ 나눔 방식 (디자인 공간 holdout 포함) 을 결과 전에 적어 두는 것이 이 논문에서 얻는 가장 큰 교훈이다 (단계 0).

**③ 우리 쪽 — DEM 잡음 바닥을 먼저 잰다.**  이 논문은 시드 반복이 없어 대리모형 오차 (V_f 시험 MAE 0.013 · 독립 시험이 아닌 것으로 보임) 가 DEM 국소 요동 (±0.007–0.014 · Fig. 2b) 과 같은 크기인지 가를 수 없다 (§12-B).  ⇒ 우리는 대표 경우 몇 개를 **시드만 바꿔 반복**해 잡음 바닥을 먼저 재고, 대리모형 오차를 그 바닥과 견준다.  (반복 궤적은 잡음 추정용이지 독립 표본이 아니다 — 1 저자 읽기 메모 §1 의 경고와 같다.)

## 9. 적용 인사이트 (우리 연구에 어떻게) ★

- **① ★ LHS → ML 인계의 보고 꼴을 이 논문 Fig. 5 처럼 짠다 — 단, 기준선과 holdout 을 더해서.**  시험 R² 와 CV-R² (평균 ± 표준편차) 를 모델마다 나란히 (Fig. 5a–c) · 고른 모델의 예측 대 참값 (Fig. 5d–f).  여기에 이 논문에 없는 셋을 더한다: ⓐ **평균만 예측하는 기준선** ⓑ **디자인 공간 holdout** (입력 상자의 한 귀퉁이 · 옛 런을 떼어 둔 시험) ⓒ **반복 CV 의 분포**.  근거 = 이 논문의 KNN 시험 R² 1.000 vs CV −0.372 (Fig. S5) — 단일 나눔 하나는 눈속임이 될 수 있고, 이 논문은 시험 점이 학습에 섞인 것으로 보인다 (§11-17).
- **② ★ 이상치 필터를 정했으면 역설계 최적점에도 그대로 다시 댄다.**  이 논문의 σ_BC 최적점 DEM 값 0.2785 는 학습에서 뺀 이상치 (0.24 · 0.27) 보다 크다 (§5-4).  ⇒ 우리 역설계 고리에 "최적점의 DEM 결과가 학습 분포의 IQR 안인가" 를 검사 항목으로 넣고, **최적화 상자를 학습 표본의 볼록 껍질 안쪽으로** 제한한다.
- **③ ★ 짧은 DEM 앞부분 + 입력으로 끝값을 맞히는 보강 (A2 · A4) 은 우리 긴 런을 줄이는 데 쓸 수 있다 — "앞부분 길이" 와 끝값 구간이 겹치지 않게 미리 적어 둔다.**  근거 = Fig. 8 (σ_BC 0.933–0.939 · V_f 0.772–0.776) 와, 앞부분 길이가 원문에 없다는 사실 (§11-⑥).
- **④ 준정상 판정은 그림으로 남긴다 (Fig. 2b · S1 꼴: 평균선 + 평균 구간 띠 + 입력 레이더).**  이 논문 S1 에서 1 억 걸음 런 둘 (Case 1_4k_286 · 1_3k_254) 은 값이 런 내내 내려가거나 (Case 1_4k_286 · 10–100 M 에 0.42 → 0.36 · 30–70 M 띠 안에서만도 ≈ 0.395 → 0.375) 계단처럼 뛴다 (Case 1_3k_254 · 0.22 → 0.37) `[판독]` · 1_4k_286 의 인쇄 평균 0.386 은 30–70 M 띠의 평균이고, 학습에 쓴 값은 마지막 40 점 평균 ≈ 0.370 이다 (Fig. S4) `[판독]` — "마지막 40 점 평균" 이 준정상이라는 가정이 깨진 경우를 그림이 드러낸다.  우리도 압력 단계마다 이런 칸 그림을 남겨 판정을 결과 전에 한다.
- **⑤ 흐름 밖: 기술자 정의를 옛 결과와 숫자로 맞춰 본다.**  이 카드는 전작 11 경우로 σ_BC = σ_e/10 S m⁻¹ · V_f = 높은 쪽 기공 관례임을 역산했다 (§3-F).  우리 기술자가 판을 바꿀 때도 **옛 런 몇 개를 새 파이프라인에 다시 넣어 같은 숫자가 나오는지** 를 확인 항목으로 둔다.

---

## 10. 인용 가능 문장 (deck / paper 용)

- "Sun et al. (Energy Storage Mater. 91, 105437, 2026) built ML surrogates on 81 DEM simulations of a twin-screw electrode-extrusion process (70 sliced-LHS cases plus 11 earlier cases), mapping six coarse-grained material and process inputs to quasi-steady void fraction, tortuosity factor and a binder–carbon network connectivity descriptor; the selected models (SVR, random forest, linear) reached mean cross-validated R² of 0.52, 0.47 and 0.74, respectively."
- "Their surrogate-based inverse designs were each checked by a single additional DEM run, with relative errors of 1.1–8.1 % (for three of the six errors, simply predicting the sample mean would do better); the connectivity optimum lay at a corner of the sampled input box."
- "The authors state that their DEM is intended 'primarily for comparative analysis … rather than for point-by-point quantitative reproduction of experimental measurements' and that the scaled screw speed 'should not be interpreted as a direct representation of the experimental screw speed' (p. 4)."
- (⛔ 쓰면 안 되는 문장: "압출 DEM 대리모형이 R² 0.9 로 미세구조를 예측한다" — 시험 R² 0.91 은 RF 의 τ_f 하나이고 시험 집합이 독립으로 보이지 않으며 (§11-17) CV-R² 는 0.47 이다 · "SHAP 이 회전수의 고른 영향을 보였다" — 그림에서 rpm 은 0 근처다 · "BC 연결도 = 전자 전도도" — 저자는 대리값이라고 했다.)

---

## 11. 원문 문제 (이 카드가 찾은 것 전수 · 인용 전에 알 것)

1. ★ **Table S1 의 포아송비 열이 영률 열의 복사다** — 다섯 줄 모두 96.88 · 91.88 · 102.39 · 75.62 · 102.39 `[본문 Table S1]`.  포아송비 범위는 0.29–0.49 (Table 1) 다.  Fig. S4 의 'Void Fraction vs BC Poisson Ratio' 칸이 이상치의 실제 ν 를 보여 준다 — 8 ≈ 0.29 · 31 ≈ 0.34 · E 75.6 점 ≈ 0.38 · F2a2500 점 · 73 ≈ 0.448 `[판독]` (0.448 = 전작 F2 의 ν · 전작 카드 §3 다) ⇒ 표의 포아송비 열은 영률 열을 잘못 옮긴 것이다.
2. ★ **void fraction 정의가 두 곳에서 반대다** — p.4 *"proportion of void space"* · p.7 *"ratio between the voxelized particle volume and the total volume"* (= 고체 분율).  값 (0.26–0.36) 으로 보면 기공 쪽이다 `[카드 해석]`.  그림은 같은 양을 "Porosity" (Fig. 4a · 8) · "Void Fraction" (Fig. 2b · 4b · 5) 로 섞어 부른다.
3. **후보 모델 수** — §2.4 목록은 8 종 (Linear 없음) · §2.5 · SI 는 "nine" · SI 그림에 Linear 가 있고 σ_BC 의 최종 모델이 Linear 다.
4. **"A3 의 V_f · τ_f R² 는 0.5 아래"** (p.12) — τ_f 의 A3 R² = 0.597 (Fig. 8g) `[판독]`.
5. ★ **"교차검증이 가장 좋은 모델을 골랐다"** (p.10) — V_f 에서 Lasso CV-R² 0.528 > SVR 0.521 (Fig. S5) · σ_BC 에서 Ridge 0.737 > Linear 0.736 (반올림 차) `[판독]`.  **"RF · Voting 이 모든 출력에서 CV-R² 가 더 높다"** (p.9) — V_f (RF 0.498 · Voting 0.448 < Lasso · SVR) · σ_BC (RF 0.570 · Voting 0.584 < 선형 셋 0.736–0.737) 에서 틀렸다.  **"선형 모델이 낮아 관계가 매우 비선형"** (p.9) — σ_BC 에서 반대.
6. **"앞부분 (early)" 시계열의 길이가 없다** — A2 · A4 가 QSS 구간 (31–70 M) 과 겹치는지 판정 불가.
7. ★ **QSS 평균 구간** — 본문은 *"last 40 recorded data points … regardless of whether the simulation ended at 70 million time steps or continued … longer"* (p.5) 인데, Fig. S1 의 1 억 걸음 런 (예: Case 1_3k_254 · 1_4k_286 · 0_5k_292) 은 회색 띠가 **0.3–0.7 ×10⁸ (= 30–70 M)** 에 있다 `[판독]` — 마지막 40 점 (61–100 M) 이 아니다.  **그림 주석만의 문제이고 학습 데이터는 본문대로다**: Case 1_4k_286 은 S1 인쇄 평균 0.386 (30–70 M) 이지만 Fig. 4b · S4 의 값은 0.370 = 마지막 40 점 평균이다 `[판독]`.  ⇒ 7 천만 걸음보다 긴 런은 S1–S3 의 인쇄 평균을 QSS 값으로 옮기지 않는다.  다만 1_4k_286 (계속 내려감) · 1_3k_254 (계단) 는 준정상 가정 자체가 약하다 (§9-④).  또 p.8 *"recorded from 30 million to more than 70-million-time steps"* 는 p.4 *"begin at the 10-millionth time step"* · S1 가로축 (≈ 1×10⁷ 부터) 과 맞지 않는다.
8. **BC 질량 분율 SHAP** — *"it is further analyzed using SHAP to quantify its influence on transport properties"* (p.9) 라 했지만 그 결과는 본문 · SI 어디에도 없다.
9. **Fig. 5a vs Fig. S5** — Polynomial (V_f) CV-R² 가 −1.150 ± 1.345 vs −1.143 ± 1.338 `[판독]`.
10. **"process-related inputs … rotation speed show a consistent impact across all three outputs"** (p.11) — Fig. 6 에서 rpm SHAP 은 세 출력 모두 0 근처 `[판독]`.  **τ_f 의 CED SHAP 이 전부 양수** · **τ_f 의 E SHAP ≈ 0 이 Fig. 4a 상관 −0.58 과 어긋남** (§5-3).  **σ_BC 의 ν · CED SHAP 부호 (Fig. 6c) 는 같은 선형 모델의 선형 계획 해 (Table S2) 와 반대**.
11. **"The consistency between cross-validation and test-set performance further confirms that the models are not overfitting"** (p.11) — V_f 0.747 vs 0.521 ± 0.314 · τ_f 0.909 vs 0.468 ± 0.228 로 차이가 크다 (§3-D).  더 큰 문제는 시험 집합이 독립으로 보이지 않는 것이다 (17 번).
12. **상대 오차 부호** — 정의 (y_pred − y_DEM)/y_DEM 은 부호가 있는데 표 · 그림은 절댓값 (§3-E).
13. **Fig. 1** 의 대리모형 상자에 신경망 그림 — 실제 모델은 scikit-learn 회귀 (신경망 없음).
14. ★ **Fig. S4 와 Table S1 의 case 41 · 72 이름이 서로 바뀌어 있다** — Fig. S4 의 '41' 점은 E ≈ 75.6 · r ≈ 3.0 · CED ≈ 2.16 · rpm ≈ 3770 (= Table S1 의 case 72 입력) · '72' 점은 E 102.4 · r 2.5 · rpm 2500 · σ_BC ≈ 0.00 (= Table S1 의 case 41 입력) `[판독 Fig. S4 · 본문 Table S1]`.  **Fig. S4 쪽이 맞다**: case ID 를 Fig. S1 의 칸 순서 (0 번부터) 로 세면 8 · 31 · 73 번이 모두 맞고, 41 번 칸 = 1_3k_299 (동시 · 3k · V_f 0.195) · 72 번 칸 = F2a2500 이다 ⇒ Table S1 의 41 · 72 행 이름이 바뀐 것이다 `[판독 · 카드 해석]`.
15. **Fig. 4a 상관 종류** · 이상치 포함 여부 미기재 · Fig. 3 Spearman 값과 다르다 (§3-G).
16. **전작 카드에 보탤 것 (고치지 않았다 · 보고만)**: ⓐ 전작 SI 값이던 CED = **1.5 kJ/m³** 가 이 논문 p.4 에 있다 ⓑ 전작 카드 §10 (B)-5 의 기공률 관례 문제 — 이 논문의 전작 경우 V_f 는 전작 Fig. 6 값보다 ≈ +0.05 높고 전작 카드의 D_eff·τ 역산값과 맞는다 (§3-F).
17. ★ **시험 집합이 독립이 아닌 것으로 보인다** — p.5 는 *"the testing subset was reserved … independent test set"* 이라 적었지만 Fig. S5–S7 에서 KNN (V_f 15 · τ_f 14 · σ_BC 14 / 16 점) 과 Polynomial (V_f 15/16 점) 이 시험 점을 정확히 되맞힌다 `[판독]`.  원인은 원문에 없다 `[카드 해석]` ⇒ 시험 R² 는 인용하지 않는다.

---

## 12. 주의 / 한계 (over-claim 방지)

**(A) 저자 스스로 밝힌 것**
- DEM 은 비교용 · 점대점 정량 재현용이 아니다 · 회전수는 축척값 (p.4).
- 대리모형은 표본 공간 안에서만 믿을 만하다 · 처음 보는 조건 · 이상 흐름 · 다른 재료에서 떨어질 수 있다 (p.13).
- 시계열 보강 모델은 역설계에 바로 못 쓴다 (p.12).
- BC 연결도는 전도도 측정값이 아닌 구조 대리값이다 (p.4).
- 계산 시간 20–40 일은 어림값이다 (SI p.2).

**(B) 이 카드가 덧붙이는 것**
- **실험 대조 0** — 이 논문에는 실험 데이터가 없다 (전작이 *"trends"* 로 실험과 견준 것을 근거로 든다 p.4).
- **반복 0** — DEM 은 경우마다 한 런 · 역설계 검증도 목표마다 한 런.  DEM 의 국소 요동 (Fig. 2b 의 ±0.007–0.014) 이 대리모형 오차 (MAE 0.013 · 시험 점 기준 §11-17) 와 같은 크기다 `[판독 · 카드 해석]` ⇒ 예측 오차의 바닥이 DEM 잡음일 수 있다.
- **출력마다 다른 정제 데이터셋** (76 · 78 · 78 경우 · 학습은 그 ≈ 80 %) — 다목적 최적화는 서로 다른 표본으로 학습한 세 모델을 함께 부른다.
- 기술자는 **출구 국소 영역 하나** — 필라멘트 전체가 아니다 (Fig. 1 의 빨간 네모).
- **공정 · 재료 전이 금지** (§0).

---

## 13. 고른 의도 대조 (1 저자의 12-23 읽기 메모 §1)

| 의도 문장 (요지) | 판정 | 원문 위치 · 값 |
|---|---|---|
| 레이더 보정 · 위시리스트에 명시 (LHS → ML 인계) | **채움** | `wishlist.md` 636 행 (이 논문 서지 · *"흐름 밖 (LHS → ML 인계)"*) · 원문 p.4 (LHS) · p.5 (ML) |
| 본문 14 쪽 · SI 7 쪽 · 공식 23.32 초 H.264 DEM 동영상 (958×720) | **채움** | PDF 14 쪽 · SI 7 쪽 · 동영상 23.32 s · 958×720 · H.264 · 25 fps (ffprobe) · 본문 p.4 *"case 1_3k_239"* |
| 자료는 요청 시 · 공개 원자료 없음 · 공개 코드 확인 안 됨 | **채움** | p.13 *"available from the corresponding authors upon reasonable request"* · 코드 문장 없음 |
| 본문 pp4–6: 81 DEM 경우 · 입력 6 · 목표 따로 (V_f · τ_f · BC 망 연결도) · 준정상 전처리 | **채움** | p.4 (70 + 11 · 입력 6) · p.5 (마지막 40 점 · 출력마다 모델 따로) · p.6 (81) |
| Fig. 5 **p9**: 모델 고르기 · 시험 비교 | **일부** | Fig. 5 는 **p.10** 이다 (p.9 는 Fig. 4 · 쪽 번호 한 칸 차이) · 내용 (9 모델 시험 R² · CV-R² · 고른 셋) 은 맞다 |
| SI Fig. S1–S3 시간 이력 · Table S1–S4 | **채움** | SI p.1–2 (S1–S3) · p.4 (S1) · p.6–7 (S2–S4) |
| LHS 대리모형 설계 · 물리적으로 뜻있는 경우 거르기 · 역설계에 쓸모 | **채움** | p.4–5 (LHS · IQR · 막힘 제거 이유) · p.11 (역설계 · DEM 재검증 — 오차 해석은 §3-E 주의) |
| 고체전해질 수송 · 접촉, 실측 DC 전도도는 LIB 압출 BC 망 기술자로 검증되지 않는다 | **채움** (원문이 같은 단서를 둔다) | p.4 *"structural proxy … rather than a directly measured electronic conductivity"* · 재료 = 액체 전해질 LIB 압출 · 고체전해질 · 접촉 저항 · 이온 전도 계산 없음 |
| 디자인 공간 holdout 과 독립 DEM 확인 런을 ML 오차와 따로 둔다 | **일부** | 독립 DEM 확인 런 = **있음** (목표 넷 · 표에 값 하나씩 · Table S3–S4) · 디자인 공간 holdout = **없음** (80/20 단일 나눔 · p.5 · 나눔 방식 미기재) |
| 시드만 바꾼 반복 궤적을 독립 재료 검증으로 치지 않는다 | **없음 (해당 데이터 없음)** | 시드 반복 언급 없음 — 반복 궤적 자체가 없다.  다만 비슷한 경우 (전작 11 = r 2.5 · CED 1.5 같은 값 · rpm · 주입만 다름) 가 섞여 있어 같은 위험의 변형이 있고 (§3-A), 시험 점 자체도 학습에 들어 있었던 것으로 보인다 (§11-17) |

---

## 14. `[미확인]` 목록 (원문에 없는 것)

- "앞부분 (early)" 시계열의 길이 · 기록점 수.
- 격자 탐색의 하이퍼파라미터 격자 · 고른 값 (SVR 커널 · C · ε, RF 나무 수 · 깊이, Ridge α 등) · 난수 시드 · 특성 스케일링.
- 시험 표본 수의 명시 (그림에서 16 점 판독 · §11-17).
- Pymoo 알고리즘 · 파레토 점 고르는 규칙 · 목적 가중.
- GeoDict 복셀 크기 · 영역 크기 · 경계 조건 · 상 전도도 · σ_BC 의 수식 정의.
- 입자 수 · AM 영률 · 마찰 · 감쇠 등 고정 DEM 값 (전작으로 넘김).
- 주입 순서의 0/1 부호화 (S1 칸 이름 0 / 1 과 a / s 의 대응은 `[카드 해석]`).
- Fig. 4a 상관 종류와 이상치 포함 여부.
- Table S3 의 단일 목표 세 열이 각각 다른 DEM 런에서 왔다는 명시.
- SHAP 설명 대상 집합 (학습 · 시험 · 전체) 과 배경 집합.
- BC 질량 분율 SHAP 결과 (본문이 하겠다고 함).
- 동영상 시간과 시뮬레이션 걸음의 대응 · 입자 색 범례.
- 활물질 화학식 (전작은 LFP).

---

## 15. 정독 요약 (질문 k · l · m — 자세한 것은 `_curation/reading/batch_339_findings.md`)

- **k (DEM 한계 문장)** — *"high-fidelity DEM simulations require the explicit tracking of large numbers of particles … sufficiently small time steps … millions of time steps, and significant computational resources … the trade-off between physical fidelity and computational cost remains one of the major limitations for the direct use of DEM in large-scale parameter screening and process optimization"* (p.2) · *"Due to the discrete nature of the DEM approach, significant temporal fluctuations are observed at the local domain"* (p.8) · *"intended primarily for comparative analysis … rather than for point-by-point quantitative reproduction"* (p.4).  점접촉 · 강체 구 · 소성 한계 = **말 없음**.
- **l (소성)** — **말 없음**.  BC 의 용융 상태를 SJKR 점착 (CED) 으로 흉내 (p.4) · 섬유는 Halpin–Tsai 유효 E 로 균질화 (p.4) · 우회의 맞춘 값 = 입력 범위 자체 (예비 시험 · 경험 p.4) · 비용 = 7 천만 걸음 × 81 경우 · 20–40 일.
- **m (받아들일 것)** — §9 ①–⑤.

---

## 16. 기술 미니-용어집 (이 논문을 읽는 데 필요한 것만)

- **LHS (Latin Hypercube Sampling)** — 입력마다 범위를 확률이 같은 칸으로 나누고 칸마다 정확히 한 점씩 뽑는 표본 설계 (McKay 1979 · 본문 ref [47]).  **sliced LHS** = 범주형 입력 (여기서는 주입 순서 두 값) 의 각 조각에 LHS 를 나눠 맞추는 변형.
- **QSS (quasi-steady state) 기술자** — 시계열의 마지막 구간 평균 (여기서는 마지막 40 기록점).
- **IQR 이상치** — 사분위 범위 IQR = Q3 − Q1 · [Q1 − 1.5 IQR, Q3 + 1.5 IQR] 밖을 이상치로 (본문 p.5).
- **CV-R² (교차검증 R²)** — 학습 집합을 k 겹 (여기서 6) 으로 나눠 한 겹씩 빼고 맞춘 R² 의 평균 · 시험 집합 R² 하나보다 덜 흔들린다.  음수 = 평균만 예측하는 것보다 못하다.
- **Ridge · Lasso** — 계수 크기에 L2 · L1 벌점을 준 선형 회귀.  **SVR** = 서포트 벡터 회귀 (커널 · 여유 폭 ε).  **KNN** = 가까운 k 개 학습 점의 평균.  **RF** = 결정 나무 여러 개의 평균.  **Voting** = 여러 모델 예측의 평균 (여기서 DT + RF).
- **SHAP** — 예측값을 기준값 (배경 평균) + 특성별 기여의 합으로 나누는 섀플리 값 기반 설명.  **TreeExplainer** = 나무 모델용 정확 계산 · **KernelExplainer** = 모델 무관 근사 (배경 집합 필요 · 여기서는 k-means 로 줄임).
- **차분 진화 (differential evolution)** — 기울기 없이 쓰는 개체군 최적화 (RF 처럼 매끄럽지 않은 대리모형에 맞다).  **선형 계획** — 선형 목적 · 선형 제약 → 최적점이 꼭짓점에 간다.  **Pymoo** — 파이썬 다목적 최적화 틀 (본문 ref [51]).
- **Halpin–Tsai** — 섬유 강화 복합재의 유효 탄성률 반경험식 (전작 카드 §4.4).  **SJKR** — 접촉 면적 × 점착 에너지 밀도로 인력을 주는 간이 JKR 점착 (전작 카드 §4.2).
- **GeoDict** — Math2Market 의 복셀 기반 미세구조 해석 상용 소프트웨어 (본문 ref [46]).

---

## 🔗 관련 카드
- 같은 DEM 모델의 전작: `sun2026_dem_extrusion_recirculation_dry_electrode` (이 카드 §3-F · §11-16 에 그 카드에 보탤 것).
- 다음 단계: `sun2026_fff_printing_extruded_filament_sph_dry_electrode_preprint` (이 논문 = 그 원고의 ref [38]).
- 같은 그룹 ML-on-시뮬: `galvezaranda2024_time_dependent_dl_calendering_microstructure` · `galvezaranda2025_paml_vgg16_dem_slurry_drying` · `vijay2025_hybrid_cgmd_dl_slurry_microstructure` · `duquesnoy2023_ml_multiobjective_manufacturing_optimization` · `duquesnoy2020_calendering_ml_mesostructure_generator`.

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 -->
