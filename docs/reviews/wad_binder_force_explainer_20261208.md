# W_ad DEM — 입자 사이 힘과 결합제가 들어가는 법 (교수님용 5 분 설명)

- **날짜**: 2026-12-08 · **트랙**: W_ad (Ag–C / VGCF 이중층 접착 · 요청 질문 (2) 의 답)
- **읽는 사람**: 전지 · 재료 교수님 (DEM 전문가가 아님)
- **지위**: 설명 문서 · 새 계산 0 건 · 값은 우리 덱 · 코드에 적힌 그대로 (파일 · 줄 = §7) · `[우리 산술]` = 덱 값으로 이 문서가 한 계산 · 결합제 값은 **가정이고 실측이 아니다**
- **1× 는 우리 가정**: 결합제 기준 1× (PVDF 꼴 8 MPa · 28 nm · 5 nm / SBR 꼴 5 MPa · 45 nm · 40 nm) 는 우리가 임의로 정한 값이다 — 등록서 표기 '45 °C 가정 [미확인] · 서지 미추정' (`docs/reviews/dft_carbon_peel_stage2_20261130/stage2_preregistration.md` L41 · 1저자 12-08 *"1× 은 우리 임의"*)
- **짝 문서**: 결합제 세기 질문 (1) 의 답 = `docs/reviews/wad_binder_screen_answer_20261208.md`

---

## 1. 한마디로

- 이 모델은 Ag–C 층과 CNF (VGCF) 층이 맞닿은 **2 µm × 2 µm 띠** 만 만든다.  입자는 3,063 개이고 크기는 실제와 같다 (축척 없음).
- 입자는 모두 **단단한 공**이다.  공의 모양은 바뀌지 않는다.
- 공 사이 힘은 넷이다.  ① 밀어내기 + 반데르발스 끌어당김 (JKR) · ② 출렁임을 죽이는 감쇠 · ③ 옆으로 미끄러지는 데 맞서는 마찰 — 이 셋은 공이 닿을 때만 걸린다.  ④ 공을 사슬로 묶는 결합 — CNF 섬유 안에서 늘 걸린다.
- **결합제 (PVDF · SBR) 는 입자로 넣지 않았다.**  결합제가 있는 런에서만, 눌렀다 푼 뒤 **닿아 있는 쌍마다 '다리' (끊어지는 용수철) 하나**를 건다.  다리는 정해 둔 힘을 넘으면 영원히 끊긴다.
- 마지막에 위쪽을 일정 속도로 당긴다.  떼는 힘 ÷ 면적 (겉보기 응력) 과 떼는 데 든 일을 잰다.

## 2. 무엇을 넣었나

```
            ↑ 0.10 m/s 로 끌어올림
 [ 상부 그립 : Ag-C 맨 위 0.25 µm 를 한 덩이로 ]
     o    *    o     o   *    o        o = 카본블랙 응집체 (지름 140 nm)
    o = o    * = o     o = o           * = Ag (지름 60 nm)
       o   o    *    o    o            = = PVDF 꼴 다리 (결합제 런만)
   ~~~~~~~~~~~~~~~~~~ 계면 ~~~~~~~~~~~~~~~~~~
       :          :                    : = SBR 꼴 다리 (결합제 런만)
    @-@-@-@-@-@-@-@     CNF 섬유 = 지름 250 nm 공 8 개를 사슬로 (- = 섬유 결합)
      @-@-@-@-@-@-@-@   6 층 · 층 사이 교차 28 곳은 고정 결합
 [ 하부 그립 : 맨 아래 CNF 층을 고정 ]
   옆 (x · y) = 주기 경계 · 한 변 2 µm
```
| 입자 | 지름 | 밀도 (g/cm³) | 접촉에 쓰는 E · ν | 개수 (시드 101) |
|---|---|---|---|---|
| CNF 섬유 마디 | 250 nm | 1.60 | 20 GPa · 0.30 (섬유 옆 방향 값) | 120 (섬유 15 가닥 × 8) |
| 카본블랙 응집체 (CB) | 140 nm | 1.58 | 5 GPa · 0.30 | 1,797 |
| Ag | 60 nm | 10.49 | 20 GPa · 0.37 | 1,146 |

- 조성 · 밀도 · 압력 이력은 원고 값이다.  탄성률 · 마찰 · 결합제 값은 가정이다 (설계 메모 `docs/reviews/dft_carbon_peel_design_memo_20261130.md` §1 · §3).
- Ag 탄성률 20 GPa 는 설계 메모가 '연화 · 가정 [미확인]' 이라 적은 값이다 (같은 메모 §3 · Ag 단입자 **실측** 정본 카드 없음).
  - 정본 카드에 있는 Ag 탄성률은 모형 입력 · 벌크 값이다 (정본 가지 12-08 fetch 끝 bc65a1f0c): `litdb/papers/park2025_li_kinetics_agc_porous_interlayer_reservoir_free.md` L143 = Ag–C 층 응력 모형 입력 (`Table 1` · refs 37–40) E_Ag 90 GPa (Ag 입경 50 nm) · 70 GPa (Ag 입경 200 nm) · ν_Ag 0.37 · `litdb/papers/niu2019_fracture_toughness_model_solids.md` L562 = 벌크 Ag 의 DFT 값 (PBE · VRH · 0 K) G 29.6 · B 103.8 GPa → E = 9BG/(3B+G) = 81.1 GPa `[우리 산술]`.  20 GPa 는 그 값들의 0.22–0.29 배다 `[우리 산술]`.

## 3. 공 둘 사이의 힘

### ① JKR — 밀어내기 + 반데르발스 끌어당김 (법선 방향)

- 식: **F = (4E\*/3R\*) a³ − √(8π W E\* a³)**
  - a = 접촉 반지름 · R\* = R₁R₂/(R₁+R₂) (두 공의 유효 반지름) · E\* = 두 공의 유효 탄성률 · W = 점착일 (두 면을 떼는 데 드는 면적당 일).
  - 첫 항 = 눌린 만큼 되미는 힘 (Hertz).  둘째 항 = 닿은 면에서 끌어당기는 힘.
- 떼려면 **F_c = 1.5 π R\* W** 만큼 당겨야 한다 (pull-off 힘).  LAMMPS 는 이 최대 인장력에 닿는 순간 접촉을 끊는다.  그래서 떼는 일이 '고정 변위 JKR' 의 0.6931 배다 — 모든 결과에 이 표지를 붙였다.
- W 는 DFT 값을 **보정 없이** 넣었다.  C–C (CB · CNF 끼리) **0.332 J/m²** · Ag–C **0.493 J/m²** · 드문 Ag–Ag 는 하한으로 C–C 값 0.332.  이것은 이상적인 흑연 기저면 값이다.  실제 카본블랙의 비정질 면 · CNF 가장자리 면 · 산소기는 이 값에 없다.
- 숫자 감각 `[우리 산술 · 덱 값과 위 식]`:

| 접점 | F_c (떼는 힘) | 무하중 접촉 반지름 a₀ | 무하중 겹침 | 떨어지는 벌어짐 |
|---|---|---|---|---|
| CB–CB | 55 nN | 13 nm | 1.6 nm | 0.6 nm |
| CNF–CB | 70 nN | 13 nm | 1.2 nm | 0.5 nm |
| CNF–Ag | 56 nN | 7 nm | 0.7 nm | 0.3 nm |
| CB–Ag | 49 nN | 9 nm | 1.2 nm | 0.5 nm |
| Ag–Ag | 23 nN | 4.5 nm | 0.45 nm | 0.2 nm |

- 한 번 닿은 쌍은 겹침이 음수가 되어도 (살짝 떨어져도) 위 '떨어지는 벌어짐' 까지는 붙어 있다.  처음부터 떨어져 있던 쌍은 끌어당기지 않는다.

### ② 감쇠 — 출렁임을 죽인다

- 식: **F_d = − η · m_eff · a · v_n** (v_n = 두 공이 가까워지는 속도 · m_eff = 유효 질량).
- 접촉은 스프링처럼 출렁이려 한다.  이 항이 그 에너지를 빼낸다.  η (쌍마다 1.8–5.0 × 10⁵, 단위 µm⁻¹ µs⁻¹) 는 **수치 안정용 선택값**이다 — 재료에서 잰 값이 아니다.
- 옆 방향 감쇠 = 법선 감쇠의 1.0 배 (덱 값 1.0 · LAMMPS 설명서 규약으로 읽음).

### ③ 옆 방향 — 접선 용수철 + 마찰

- 공이 옆으로 밀리면 접선 용수철 (Mindlin) 이 버틴다.  덱은 강성 칸을 비워 (NULL) 둔다 — LAMMPS 가 그 쌍의 탄성률 · 포아송비로 계산하는 규약이다 [LAMMPS 설명서 규약 · 우리 소스 대조는 안 함].
- 버티는 힘이 한도를 넘으면 미끄러진다.  마찰계수 **μ = 0.30** (모든 입자 쌍 · 가정).
- 구름 저항 · 비틀림 저항은 넣지 않았다 (설계 메모 §3 의 구름 마찰 0.05 는 덱에 들어가지 않았다).

### ④ CNF 섬유 결합 — 섬유를 '구슬 사슬' 로

- CNF 한 가닥 = 지름 250 nm 공 8 개를 2 µm 주기로 이은 사슬이다 (결합 type 1 · 120 개).
- 이 결합의 늘이기 강성 1.96 × 10⁷ nN/µm 는 **탄성률 100 GPa · 지름 250 nm · 마디 간격 250 nm 막대의 EA/L** 과 같다 `[우리 산술]`.  굽힘 · 비틀림 강성도 같은 막대 식이다.
- 위아래 층이 엇갈리는 28 곳은 교차 결합 (type 2 · 탄성 · 가정 값) 으로 묶었다.
- Stage 1–5 (결합제 런 포함) 에서는 둘 다 **끊기지 않는다** (결합제 런의 문턱 10⁶–10⁷ nN).  섬유 결합이 끊기는 경우는 Stage 6 의 'vgcfbreak' 팔 (결합제 없음) 에서만 따로 시험했다.

### ⑤ 결합제 다리 — 결합제 있음 런에서만 (§5)

### ⑥ 판 · 바닥 · 끌림

- 누를 때 위 · 아래 판 = Hertz 벽 (E 20 GPa · ν 0.30 · 마찰 0).  당길 때는 바닥 벽 하나만 남는다.
- 누르기 · 정착 단계에서만 전역 끌림 (속도에 비례하는 저항 · 0.12 · 0.15) 을 켠다.  **당기는 동안은 끈다.**
- 중력은 없다.

## 4. 한 번의 계산 순서

1. **침대**: CNF 6 층 (1.5 µm) 위에 Ag–C 를 느슨하게 쌓는다 (목표 기공 38 %).
2. **누름**: 파우치 = 1 MPa 로 누른다.  몰드 = 150 MPa 로 붙인 뒤 20 MPa 로 내린다 (위판을 압력에 맞춰 움직이는 서보).
3. **풀기 (방식 B)**: 0 MPa 까지 푼다.  남은 접촉 · 겹침을 기록한다.
4. **(결합제 런만) 다리 걸기**: 그때 닿아 있는 쌍마다 다리 하나 → 0 MPa 에서 다시 정착 (최대 3 회).
5. **당김**: Ag–C 맨 위 0.25 µm 를 묶어 0.10 m/s 로 위로 당긴다.  맨 아래 CNF 층은 고정.
6. **읽기**: σ = F ÷ (2 µm × 2 µm) · 계면 띠의 벌어짐 δ · 끊긴 다리 수 · 어디서 갈라졌나.

## 5. 결합제는 이렇게 들어간다

**(1) 입자는 없다.**  PVDF (Ag–C 고체의 ≈9 vol%) 와 SBR (VGCF 고체의 ≈46 vol%) 의 부피는 **빈 공간**으로 남는다 `[우리 산술 · 코드의 조성식]`.

**(2) 다리는 두 종류다.**

- type 3 = Ag–C 입자 (CB · Ag) 와 CNF 가 닿은 곳 = **계면** (SBR 꼴)
- type 4 = Ag–C 입자끼리 닿은 곳 = **Ag–C 층 안** (PVDF 꼴)
- CNF 끼리 닿은 곳 (VGCF 층 안) 에는 다리를 걸지 않는다.

**(3) 다리 하나 = 용수철 넷 + 끊김 규칙.**  늘이기 · 옆밀기 · 비틀기 · 굽히기 용수철이 있다.

| 기준 (1×) 값 — 전부 '45 °C 가정 [미확인]' | 계면 (SBR 꼴 · type 3) | Ag–C 안 (PVDF 꼴 · type 4) |
|---|---|---|
| 재료 강도 가정 σ_b | 5 MPa | 8 MPa |
| 다리 반지름 r_b | 45 nm | 28 nm |
| 끊기는 늘음 u_break | 40 nm (기준 길이 80 nm 의 50 %) | 5 nm (기준 길이 50 nm 의 10 %) |
| 끊기는 당김힘 f_rc = σ_b π r_b² | 31.8 nN | 19.7 nN |
| 끊기는 옆밀기 힘 f_sc | 19.1 nN | 11.8 nN |
| 늘이기 강성 k_r = f_rc / u_break | 795 nN/µm (0.80 N/m) | 3,941 nN/µm (3.9 N/m) |
| 이 강성이 뜻하는 탄성률 `[우리 산술]` | 10 MPa | 80 MPa |
| 끊길 때까지 쌓이는 일 ½ f_rc u_break `[우리 산술]` | 636 aJ | 49 aJ |

- **끊김 규칙**: |f_r|/f_rc + |f_s|/f_sc + |τ_t|/τ_tc + |τ_b|/τ_bc ≥ 1 이면 그 다리는 영원히 끊긴다 (다시 붙지 않는다).
  - **당길 때만이 아니라 눌릴 때도 끊긴다.**  Stage 2–5 결합제 런 (Stage 2 · 3 · 5) 은 LAMMPS 기본 `frame average` 로 돌았다 (덱이 `frame` 을 적지 않는다 · `scripts/carbon_peel_stage2_run.py` L105 · 바이너리 = 상류 stable_30Sep2026_update1 · 핀 098ffdefa525 · `docs/reviews/dft_carbon_peel_stage2_20261130/stage2_preregistration.md` L14).  이 규칙은 f_r 의 크기 (|f_r|) 를 세므로, 다리는 압축에서도 인장과 대칭으로 끊긴다 — 다른 성분이 0 이면 PVDF 꼴 5 nm · SBR 꼴 40 nm 를 늘든 줄든 끊긴다.  상류 LAMMPS 설명서의 식 (부호 있는 f_r · 압축은 안 끊김) 과 다르다.  Stage 5 는 압축 파단과 인장 파단을 따로 기록하지 않았다.
  - 근거 (리포 기록): `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` L327 · L350 · L433 (`RQ3BR-P201` · 상류 소스 판독) · `scripts/req03_trackb_twosphere.py` T1c (L115 · L152–208 · L656–658 · 두 공 순수 압축 시험) · 그 결과 `docs/data/req03_trackb_twosphere_20261207/req03_trackB_twosphere_results.json` (T1c PASS · `n_broken_compression` 1) · 기본값 = `docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/lammps_098ffdefa525_bpm_excerpt.json` (상류 bond_bpm_rotational.cpp L118 `frame_style = AVERAGE` · 판정식 L482 `fabs(Fr_elastic_mag)` · 설명서 L330 기본값).
  - 비틀기 · 굽히기 문턱 (100 nN·µm) 은 다리 힘 × 반지름 (≈0.6–1.4 nN·µm) 보다 두 자릿수 크다 `[우리 산술]`.  그래서 끊김은 사실상 **법선 방향 (당김 · 누름) 과 옆밀기**가 정한다 (등록서 표현 '인장 · 전단 파단 지배' 에는 누름이 빠져 있다).
- **다리와 JKR 는 같이 작동한다.**  다리가 걸린 쌍에도 반데르발스 힘이 그대로 있다.  다리가 끊기면 JKR 만 남는다.
- **접점 하나로 견주면** `[우리 산술 · 1×]`: CB–CB 접점의 반데르발스 떼는 힘은 ≈55 nN 이고 PVDF 다리는 ≈20 nN (0.36 배) 이다 — **다리가 더 약하다.**  대신 다리는 5 nm (SBR 은 40 nm) 늘어나야 끊기고, 반데르발스 접촉은 0.6 nm 벌어지면 떨어진다.  다리는 '약하지만 멀리까지 붙잡는' 힘이다.
- **세기 배수** (0.1× · 1× · 10×): 힘 · 강성을 함께 곱하고, 끊기는 늘음 (5 · 40 nm) 은 그대로 둔다.  감쇠는 √배수로 키운다.  그래서 10× 다리는 같은 접점 반데르발스 힘의 3.6–8.4 배다.

## 6. 이 모델이 담지 못하는 것

1. **결합제 부피** — 빈 공간이다.  결합제가 기공을 메우거나 입자를 덮는 효과가 없다.
2. **누를 때의 결합제** — 다리는 다 누르고 푼 뒤에 건다.  가압 중 결합제가 입자 재배열을 막는 효과가 없다.
3. **떨어진 이웃 사이의 다리** — 닿아 있는 쌍에만 하나씩 건다.  문헌 DEM 은 조금 떨어진 이웃까지 결합을 만든다 (중심 거리 ≤ 1.67 × (R₁+R₂) 이면 결합 · 정본 카드 `litdb/papers/ge2022_xct_initial_structure_dem_calendering_nmc333.md` L106 · `litdb/papers/lyu2025_3d_dem_drying_calendering_lib.md` L46).
4. **VGCF 층 안의 SBR** — 없다.  CNF 끼리는 탄성 골격 결합만 있고 끊기지 않는다.
5. **고분자다운 거동** — 다리는 선형 용수철 + 취성 파단이다.  소성 늘어남 · 점탄성 · 속도 의존 · 다시 붙음이 없다.
6. **결합제 물성 근거** — 45 °C 가정 [미확인] 이고 실측이 아니다 (등록서가 '서지 미추정' 이라 적는다).
7. **실제 표면의 점착** — W 는 DFT 이상 흑연 기저면 값이다.  비정질 카본블랙 · CNF 가장자리 면 · 산소기 · 거칠기는 W 밖이다.
8. **입자 모양 변형** — 단단한 공이다.  카본블랙 응집체는 140 nm 공 하나, CNF 는 250 nm 공 사슬이다.
9. **전극 전체** — 2 × 2 µm 상자의 계면 띠뿐이다 (실제 두께 Ag–C 8 µm + CNF 35 µm 가 아니다).
10. **실험 조건** — 당김 0.10 m/s 는 실험보다 훨씬 빠르다 (문헌 박리 시험 예 0.01 m/min · `litdb/papers/zhang2026_xct_dem_cathode_calendering_peel_calibration.md` L158 — 우리 당김은 그 600 배 `[우리 산술]`).  온도 (45 °C 는 표지일 뿐) · Li · 전기화학이 없다.
11. **결과의 뜻** — 이 상자의 '겉보기 최대 인장응력' 과 '분리 일' 이다.  실제 전극의 박리 강도 (N/m) 와 바로 같은 양이 아니다.
12. **눌려도 끊기는 다리** — Stage 2–5 결합제 런은 LAMMPS 기본 `frame average` 를 써서 다리가 압축에서도 인장과 대칭으로 끊긴다 (|f_r| ≥ f_rc · 상류 설명서의 식과 다름 · §5 (3)).  다리 건 뒤 0 MPa 재정착이나 당김 중 옆으로 눌리는 쌍에서도 끊길 수 있다.  Stage 5 는 압축 파단과 인장 파단을 따로 기록하지 않았다 — 끊긴 다리 수에 눌려 끊긴 것이 섞여 있을 수 있다.

## 7. 근거 (파일 · 줄)

| 내용 | 근거 |
|---|---|
| 입자 지름 · 밀도 · E · ν · 단위 (1 GPa = 10⁶ · 1 J/m² = 10³ 덱 단위) | `scripts/carbon_peel_stage1_run.py` L64–65 · L68–69 · L73–74 |
| 쌍별 W (C–C 0.332 · Ag–C 0.493) · γ = W/2 · E\* 입력 환산 | `scripts/carbon_peel_stage1_run.py` L83–96 · L16 (흑연 기저면 표지) |
| 감쇠 η 표 · E 를 바꿀 때 η 환산 | `scripts/carbon_peel_stage1_run.py` L75–81 · `scripts/carbon_peel_stage2_run.py` L76 |
| pair_coeff 꼴 (jkr · mindlin · 마찰 0.30 · viscoelastic) | `scripts/carbon_peel_stage2_run.py` L82–91 |
| JKR 힘 식 · F_c = 1.5πR\*W · 떨어지는 거리 · 감쇠 식 (LAMMPS 소스 판독) | `docs/reviews/dft_carbon_peel_front_20261130/stepB2_lammps_jkr_prereg_predictions.md` §1 · §2 |
| 0.6931 배 표지 | 같은 문서 §2 · `docs/reviews/dft_carbon_peel_stage2_20261130/stage2_preregistration.md` §1 |
| CNF 사슬 · 교차 결합 28 · 섬유 결합 값 | `scripts/carbon_peel_stage1_run.py` L130–210 · L346–348 |
| 결합제 다리 값 (type 3 · 4 · 배수 · √배수 감쇠) | `scripts/carbon_peel_stage2_run.py` L99–114 · `docs/reviews/dft_carbon_peel_stage2_20261130/stage2_preregistration.md` §2 Block 2B |
| 다리를 거는 곳 (닿은 쌍 · type 3 / 4 가르기) | `scripts/carbon_peel_stage2_run.py` L988–1055 (L1018–1027) · 닿은 쌍 목록 L118–196 (L165) |
| 끊김 규칙 (\|f_r\| · 기본 `frame average` = 압축에서도 끊김) | `scripts/carbon_peel_stage2_run.py` L105 (`frame` 없음) · `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` L327 · L350 · L433 (`RQ3BR-P201`) · `scripts/req03_trackb_twosphere.py` L115 · L152–208 · L656–658 (T1c) · `docs/data/req03_trackb_twosphere_20261207/req03_trackB_twosphere_results.json` (T1c PASS) · `docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/lammps_098ffdefa525_bpm_excerpt.json` (상류 소스 L118 · L482 · 설명서 L330) — ⚠ `docs/reviews/dft_carbon_peel_front_20261130/stepB3_lammps_bpm_prereg_predictions.md` §1 의 식은 상류 설명서를 옮겨 절댓값이 빠졌다 |
| overlay (JKR 와 같이) | `docs/reviews/dft_carbon_peel_front_20261130/stepB3_lammps_bpm_prereg_predictions.md` §1 · `scripts/carbon_peel_stage2_run.py` L105 (`overlay/pair yes`) · `scripts/carbon_peel_stage5_p1_closure_run.py` L441 (`special_bonds lj/coul 1.0 1.0 1.0` = 다리가 걸린 쌍의 JKR 를 끄지 않음) |
| 누름 · 풀기 (서보 · 벽 · 끌림 0.12) | `scripts/carbon_peel_stage2_run.py` L198–355 · L723–725 |
| 다리 건 뒤 재정착 · 당김 · σ 정의 · 바닥 벽 | `scripts/carbon_peel_stage5_p1_closure_run.py` L472–483 (재정착) · L504 (상부 그립 = Ag–C 맨 위 0.25 µm) · L532–549 (당김 · 힘 · 띠 벌어짐) · L550 · L188 · L209 (σ = F ÷ (A_app × 1,000) · 덱 · 후처리) · L455 (바닥 벽) |
| 결합제 다리 부피 없음 (조성식 · 입자 부피에 PVDF · SBR 안 넣음) | `scripts/carbon_peel_stage1_run.py` L117–126 · L224 |
| 당기는 동안 인공 끌림 없음 | `scripts/carbon_peel_stage1_run.py` L900 |
| 상자 · 입자 수 · 압력 이력 · 45 °C 가정 표지 | `docs/reviews/dft_carbon_peel_stage2_20261130/stage2_preregistration.md` §1 · §2 · `docs/reviews/dft_carbon_peel_design_memo_20261130.md` §1–§3 |

## 고친 곳 (12-08 · agy 반박 HIT2F-WADB-1208 반영)

판정문 = `docs/reviews/agy_review_hit2frames_wadb_20261208.md` (Part B) · 1저자 12-08 *"권고대로"* · 글만 고쳤다 (새 계산 · 새 런 0 건).

| 판정 ID | 자리 | 무엇을 |
|---|---|---|
| `WADB-P1-01` | §5 (3) 끊김 규칙 · §6 12 · §7 근거 표 | 옛 "f_r/f_rc + \|f_s\|/f_sc + …" → 새 "\|f_r\|/f_rc + \|f_s\|/f_sc + …" · 옛 "끊김은 사실상 당김과 옆밀기가 정한다" → 새 "법선 방향 (당김 · 누름) 과 옆밀기가 정한다" · 한 문장 더함 (§5 (3) · §6 12): Stage 2–5 결합제 런은 LAMMPS 기본 `frame average` 라 압축에서도 인장과 대칭으로 끊긴다 (상류 설명서 식과 다름 · Stage 5 는 압축 · 인장 파단을 따로 기록하지 않음) · 근거 = `RQ3BR-P201` · T1c |
| `WADB-P3-01` | §7 근거 표 (재정착 · 당김 · σ · 바닥 벽 행) | 옛 "L441 · L455 · L472–483 · L504 · L531–548" (L441 = `special_bonds` · L531 = 빈 줄) → 새 "L472–483 · L504 · L532–549 · L550 · L188 · L209 · L455" · L441 은 overlay 행으로 옮김 |
| `WADB-P3-04` | §2 Ag 탄성률 줄 | 옛 "Ag 단입자 정본 카드 없음" → 새 "Ag 단입자 **실측** 정본 카드 없음" + 모형 입력 · 벌크 값 카드 둘 (park2025 L143 · niu2019 L562) |
| (1저자 12-08) | 머리 | 한 줄 더함: 1× 결합제 값은 우리 가정 (등록서 표기 '45 °C 가정 [미확인] · 서지 미추정') |
