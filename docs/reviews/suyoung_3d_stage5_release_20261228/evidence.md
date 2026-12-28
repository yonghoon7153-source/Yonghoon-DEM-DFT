# 단계 5 근거 — 복합 양극을 누르고, 붙들고, 놓을 때 우리 논문들이 말하는 것

> 논문 가지 `b8d947f0d` (982 편) 의 digest 에서 읽은 것만 썼다 (2026-12-28).  `L` = 그 digest 의 줄 번호.  여기 쓴 숫자가 온 줄의 글은 `quotes_new.tsv` 에 글자 그대로 있다.
> **값의 꼴** — **잼** = 저자가 잰 값 · **읽음** = 그림에서 읽은 값 · **셈** = 카드가 셈한 값 · **고름** = 저자가 고른 입력 · **맞춤** = 맞춘 값 · **[셈]** = 이 글에서 한 손셈.
> **상태** — 누른 채 · 놓은 뒤 (다이 안) · 꺼낸 뒤 (다이 밖).  셋은 다른 양이다.
> **되돌아옴** = (놓은 뒤 높이 − 누른 채 높이) ÷ 누른 채 높이.  옆 압력 = 누르는 방향에 직각인 압력.
> 우리 침대 = NCM 6 µm 16 알 + 전해질 1 µm 2,555 알 (고체의 57 vol% 가 NCM [셈]) · 300 MPa 로 누르고 몇 MPa 까지 놓는다.

## 0. 설계에 바로 쓰는 것

| 정할 것 | 권고 | 까닭 (절) | 얼마나 믿나 |
|---|---|---|---|
| 점착 팔 | **둘이 아니라 셋**: 없음 · 0.28 J/m² (눌린 면만) · 눌린 면이 끝까지 안 떨어짐 | 0.28 은 약한 쪽이라 "없음" 과 거의 같은 답이 나올 수 있다 → 두 팔이 참값을 감싸지 못한다 (c · g) | 보통 — 근거 셋: 소성 구의 식 하나 (유효 범위의 가장자리) · 펠릿을 깨서 얻은 에너지가 스무 배 · 잰 이온 길이 식보다 훨씬 많이 남음.  우리 펠릿 DEM 의 "점착을 바꿔도 같음" 은 근거로 세지 않는다 (c-3) |
| 점착의 규칙 | 조각마다 겪은 가장 큰 압력을 기억한다 · 한 번 떨어지면 다시 안 붙는다 · 넣기 전에 납작한 덩이 둘을 눌렀다 떼는 시험을 격자 둘에서 한다 | 이력이 없으면 닿은 적 없는 면도 붙고, 떼는 일이 격자 크기를 따라간다 (c · e) | 높음 |
| 유지 | 힘이 고를 때까지만 (봉인한 단계 ③ 의 멈춤 규칙).  "실험의 유지" 라고 부르지 않는다 | 실험은 대개 1–15 분이고 그동안 더 눌린다.  그 몫은 0–4 %p 로 갈린다 (d) | 높음 |
| 놓는 길 | 계단: 300 → 200 → 100 → 50 → 30 → 10 → 3 MPa → 뚜껑이 떨어질 때.  계단마다 멈춰 읽는다.  30 MPa 아래는 속도를 1/4 로 | 되돌아옴의 4 분의 1 에서 절반이 꼭대기 압력의 10 % 아래에 몰려 있다 (a) | 높음 |
| 곁 팔 | 놓는 속도 절반 하나 · 놓을 때 감쇠 없음 하나 | 우리 2D 는 네 배 느리게 놓자 +28 %, 옛 규칙의 작은 침대는 감쇠를 빼자 14.7 → 36.4 % (h) | 높음 |
| 격자 | 접촉 넓이와 되돌아옴은 8 ↔ 12 칸 한 짝에서 따로 잰다 | 응력은 맞는데 접촉 넓이는 격자를 따라 계속 준 예가 있다 (e) | 높음 |
| 읽을 것 | ① 정한 압력마다 높이와 안쪽 기공 ② **옆 압력** ③ AM–AM · AM–SE · SE–SE 를 따로: 힘이 남은 접촉 수 · 힘 · 넓이 ④ 뚜껑이나 바닥에서 들뜬 틈 · 가로 금 ⑤ 두 재료의 평균 응력 (몫이 아니라) ⑥ 누른 채와 놓은 뒤의 틈 분포를 칸 단위로 | b · e · f | 높음 |
| 견줄 값 | h-3 의 표.  전도도는 "내림" 길하고만 견준다 | b | 높음 |
| 이미 정해 둔 일 | 등록 전에 **판 마찰**의 짝 하나 · 놓을 때 **감쇠**만 바꾼 짝 하나 (12-23 결정) | `docs/reviews/suyoung_3d_engine_v2_20261222/decisions_after_attack_20261223.md` §3 · 작은 침대에서는 판 마찰 0.25 가 기공을 0.19 → 0.48 로 바꿨다 (같은 폴더 `notes.md` 의 `EV2A-15`) | – |

**지금 엔진에 아직 없는 것** (2026-12-28 에 코드를 읽음 · `scripts/suyoung_3d_engine_v2.py`) — 단계 5 의 등록 전에 정할 일이다:
- 놓을 때 판은 **누르는 바탕 속도 그대로 한 번에** 올라간다.  계단도, 끝에서 늦추는 것도 없다 (코드 1712–1719 줄).  누를 때는 목표의 0.75 배부터 1/4 로 늦춘다 (132 줄).
- 안쪽에서 읽는 응력은 **세로뿐**이다 (1489–1490 줄).  옆 압력은 적히지 않는다.
- 하중 몫은 한 재료라도 당겨지면 **빈칸**이 된다 (1500 줄 · 머리글 55–56 줄).  f 의 손셈대로면 놓는 동안 대부분 빈칸이다 → 재료마다의 하중을 따로 적는다.
- 점착과 판 마찰 (134 줄) 이 없다.

---

## a. 놓으면 두께와 기공이 얼마나 되돌아오나

**답** — 다이 안에서 전해질만이면 1.6–2.8 % (300–400 MPa), 활물질만이면 재는 곳마다 3.8 · 4 쯤 · 7.9 % 다.  **황화물 복합 양극의 두께를 누른 채와 놓은 뒤로 짝지어 잰 논문은 찾지 못했다.**  가장 가까운 것은 NCM 에 무른 가루 (황산나트륨) 를 섞은 정제로 2.9–3.8 % 다.

### a-1. 다이 안에서 하중만 뺐을 때

| 무엇 | 압력 (MPa) | 두께 되돌아옴 | 기공 (누른 채 → 놓은 뒤) | 꼴 · 조건 | 자리 |
|---|---|---|---|---|---|
| 전해질 Li₅.₅PS₄.₅Cl₁.₅ | 300 → 0.11 | **+1.62 %** | 7.6 → 8.6 % | 잼 (기공은 셈) · 피스톤 사이 두께 · 시료 하나 · 잰 오차의 2 배쯤 | `miss2026_insitu_conductivity_porosity_pressure_compaction` L96, L115, L129, L197, L338 |
| 같은 전해질 | 400 → 0.11 | +2.76 % | 4.3 → 6.3 % | 〃 | `miss2026_insitu_conductivity_porosity_pressure_compaction` L98, L131 |
| 전해질 Li₆PS₅Cl | ≈900 → 0 | ≈4.7 % | – | 읽음 · 몇 초 안에 끝남 | `lee2025_heckel_argyrodite_powder_densification_nanoindentation` L24, L184 |
| 전해질 β-Li₃PS₄ 가루 | 1,500 → 10 | +6.9 % | – | 읽음 · 고체가 탄성으로 늘어난 만큼이라 빈틈이 다시 열린 증거는 없음 | `heck2026_densification_sulfide_se_binder_scalable` L24, L143 |
| 활물질 NCM622 (다결정) | 300 → 0.11 | **+7.90 %** | 18.0 → 23.9 % | 잼 (기공은 셈) · **피스톤과의 틈이 섞였을 수 있음** · 카드의 판정 = 위 끝 · 불확실 | `miss2026_insitu_conductivity_porosity_pressure_compaction` L109, L135, L278, L334 |
| 활물질 NCM | 292 → 0 | +3.8 % | – | 읽음 · 정제 시험기 · 장치 변형을 뺌 | `yano2024_eepa_binary_mixture_plasticity_compression_dem` L152, L157, L160 |
| 활물질 NCM622 + 탄소 3 + PTFE 2 wt% | 290 → 0 | 4 % 쯤 (힘이 0 이 되는 펀치 간격의 비 0.96) | – | 읽음 · 한 사람만 읽은 값 | `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` L68, L116, L188 |
| **NCM + 황산나트륨** 22 · 53 · 72 vol% | 291–292 → 0 | **+3.8 · 2.9 · 3.0 %** | – | 읽음 · 황산나트륨은 황화물 전해질 대신 쓰는 무른 가루 | `yano2024_eepa_binary_mixture_plasticity_compression_dem` L150, L152, L157, L233 |
| 약 가루: 무른 것 + 잘 깨지는 것 | 300 | 따로 2.48 · 5.36 %, 무게 반반이면 3.49 % | – | 읽음 · 다른 두 섞음도 두 끝 사이 | `berkenkemper2023_compressibility_descriptors_binary_mixtures_deformation` L124, L125, L126 |

- 정제 시험의 3.8 · 2.9 · 3.0 % 는 가장 많이 눌린 순간부터 센 값이다.  꼭대기 압력의 순간부터 세면 1.8 (NCM 만) · 2.0 · 1.1 · 1.6 % 다 [셈] (`yano2024_eepa_binary_mixture_plasticity_compression_dem` L153, L156).
- 전해질의 1.6–2.8 % 는 고체 자체가 늘어나는 크기 (1.4–1.8 % · 셈) 와 같은 자릿수다 (`miss2026_insitu_conductivity_porosity_pressure_compaction` L279).  활물질은 그렇지 않다: 눌린 몫의 28.1 % 를 되돌린다 (전해질은 7.8 % · 셈 · L169).

### a-2. 다이에서 꺼낸 뒤

| 무엇 | 되돌아옴 | 꼴 | 자리 |
|---|---|---|---|
| 전해질 (400 MPa 뒤) | 두께 **+6.5 %** | 읽음 | `miss2026_insitu_conductivity_porosity_pressure_compaction` L142 |
| 활물질 NCM622 (400 MPa 뒤) | 두께 **+1.7 %** — 다이 안에서 놓았을 때보다 5 % 얇다 | 읽음 | `miss2026_insitu_conductivity_porosity_pressure_compaction` L143 |
| 활물질 NCM622 + PTFE (290 MPa) | **부피** +13.16 % | 잼 | `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` L120 |
| 전해질 (0.3 GPa · 1.7 GPa) | 0.3 GPa 에서는 차이가 안 보임 · 1.7 GPa 에서 상대밀도 −3.7 · −2.7 %p ("꺼낸 뒤" 가 10 MPa 를 건 값) | 읽음 | `schneider2023_particle_size_pressure_transport` L10, L82 |

### a-3. 순서가 뒤집히는 자리 — 분명히 적는다

| 물음 | 한쪽 | 다른 쪽 | 읽는 법 |
|---|---|---|---|
| 활물질과 전해질 가운데 누가 더 되돌아오나 | 다이 안: 활물질 7.90 > 전해질 1.62 % (`miss2026_insitu_conductivity_porosity_pressure_compaction` L96, L109) | 꺼낸 뒤: 전해질 6.5 > 활물질 1.7 % (같은 논문 L32, L142, L143) | **같은 논문 안에서 순서가 반대다.**  다이 안 활물질 값에 피스톤 틈이 섞였다는 의심 (L278) 과 맞는다.  다른 두 곳의 다이 안 값은 그 절반이다 (a-1) |
| 붙이는 것을 넣으면 | 줄어든다: 약 가루 8.0 → 3.6 % (`armstrong1974_elastic_recovery_surface_area_compacted_powders` L22, L24) | 늘어난다: 전해질 시트에 고무 바인더 3 wt% 6.7–9.2 % (`heck2026_densification_sulfide_se_binder_scalable` L24) | "바인더" 와 "면의 점착" 은 다른 것이다.  우리 점착 팔은 앞쪽 (면이 붙음) 이다 |
| 전해질 압밀체가 꺼낸 뒤 부푸나 | 400 MPa 에서 +6.5 % (`miss2026_insitu_conductivity_porosity_pressure_compaction` L142) | 0.3 GPa 에서 차이가 안 보임 (`schneider2023_particle_size_pressure_transport` L82) | 뒤의 "꺼낸 뒤" 는 10 MPa 를 건 값이라 같은 상태가 아니다 |

### a-4. 황화물 복합 양극 — 가장 가까운 셋

1. **없다고 적은 논문 둘**: 단일 재료만 잰 논문이 "복합 전극 자료는 없다" (`miss2026_insitu_conductivity_porosity_pressure_compaction` L23) 고, 복합 양극의 전도도를 잰 논문도 놓으며 되돌아간 두께와 기공은 없다 (`schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L27).
2. **CT 로 본 것 하나** (NCM111 + LGPS + 탄소): 50 MPa 로 누른 채와 0 MPa 로 뺀 뒤를 견줘 빈틈에 뚜렷한 변화가 없다고 적었다.  단면 한 장씩이고 숫자는 없다 (`sakka2022_operando_xct_pressure_porosity_tortuosity_anisotropy_ncm111_lgps` L137).
3. **한 논문의 두 값** (NCM82 : Li₆PS₅Cl 70 : 30 wt · 375 MPa): 누른 채 상대밀도 0.870 (띠 0.835–0.903 · 읽음) = 기공 13 % [셈] ↔ 놓은 뒤 단면의 기공 11.8–14.9 % (읽음) (`schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L271, L105).  재는 법이 달라 (모터 걸음 ↔ 단면 사진) 차이를 가르지 못한다.
   - ⚠ 같은 그림에서 2 → 375 MPa 로 올리면 두께가 0.844 배 (0.791–0.899) 가 된다 (전해질만은 0.941 · L270, L272).  이미 눌렸던 시료라면 되돌아옴 19 % (11–26) 에 해당한다 [셈].  그러나 미리 누른 시료인지 적혀 있지 않고 (L278) 장치 변형 1 % 가 두께 2 % 다 (L277) → **견줄 값으로 쓰지 않는다.**

### a-5. 계산은 거의 늘 실험보다 크게 되돌아온다

| 계산 | 계산 ↔ 실험 | 꼴 | 자리 |
|---|---|---|---|
| DEM · 두 가루 (접촉에 소성) · 300 MPa | 높이 8.5–9.2 ↔ 2.9–3.8 % | 셈 ↔ 읽음 | `yano2024_eepa_binary_mixture_plasticity_compression_dem` L36 |
| DEM · 정제 (점착 900 J/m²) | 6.0 ↔ 4.2 % (상대밀도 0.99) · 2.5 ↔ 3.7 % (0.85) | 셈 | `zunker2025_dem_large_deformation_compaction` L87, L329 |
| DEM · 전극을 압입 | 깊이의 25 ↔ 16 % | 읽음 | `ngandjong2021_dem_calendering_digital_twin` L719 |
| 소성 구 DEM 의 식을 전해질에 넣음 | 부피 12 % 쯤 → 다이 안 잰 값의 2.5–5 배 | 셈 | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L274 |
| 탄성 구 DEM · 전극 200 MPa | 기공 15 → 32 % (놓은 뒤 값에만 맞춤) | 읽음 | `zhang2026_xct_dem_cathode_calendering_peel_calibration` L176 |
| 복합 양극 DEM 둘 | 10.0 · 2.9 % (유지 없음 · 4 ms) · 84 → 95 µm (13 % [셈]) — 견준 실험 없음 | 셈 · 읽음 | `benhadjali2026_wip_vs_cup_pressing_assb_cathode_dem` L164, L170 · `dem_mechanical_stresses_ssb_electrode_cycling` L67 |

### a-6. 어디에 몰려 있나 — 아주 낮은 압력

| 논문 (모두 계산) | 꼭대기 압력의 몇 % 까지 뺐을 때 | 아직 남은 되돌아옴 | 자리 |
|---|---|---|---|
| 소성 구 DEM | 20 · 10 · 5 % | 35–37 · 22–24 · 14–16 % (읽음) | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L151 |
| 붙은 구 DEM | 10 % · 1 % | 43–56 % · 20–40 % (읽음) | `gonzalez2019_loading_unloading_contact_law_bonding_strength_die_compaction` L50, L164 |
| 알갱이마다 유한요소 (금속 가루 · E 170 GPa) | 2000 → 100 → 0 MPa | 기공 +4.0 · +3.6 %p 다음에 +8.8 · +10.0 %p (펀치가 떨어진 뒤의 이동이 섞였을 수 있음) | `pycompact2025_dem_mpfem_workflow` L310, L338, L340 |
| 탄성 구 DEM (전극) | 200 → 5 → 0 MPa | 절반쯤이 5 MPa 아래 (읽음) | `zhang2026_xct_dem_cathode_calendering_peel_calibration` L181 |
| 전극 DEM | 10 % 까지 · 1 % 까지 | 되돌아옴 5.5 → 8.7 % (읽음) | `lundkvist2024_dem_elastic_plastic_viscoelastic_liion_electrode_layer_relaxation` L129, L131 |

→ **"놓은 뒤" 라고만 적으면 값이 두 배까지 달라진다.**  읽는 압력을 먼저 정한다.  실험의 놓은 압력은 0.11 MPa (잼 · `miss2026_insitu_conductivity_porosity_pressure_compaction` L197) 라, 우리 엔진이 '뚜껑이 떨어졌다' 고 보는 문턱 (0.1 MPa · 코드 127 줄) 과 같은 자리다 → **실험과는 '떨어질 때' 값으로 견준다.**

### a-7. 무엇이 크기를 정하나

- **접촉 압력 ÷ 탄성률에 비례한다** (부착이 없을 때 · `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L24).  접촉 압력은 항복을 따라가므로, 항복이 0.30 → 0.43 이면 되돌아옴이 1.4 배다 [셈].  놓기 시작할 때의 강성은 탄성률과 눌린 정도가 정하고 항복과 무관하다 (`martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem` L27) — 곧 **탄성률 22 GPa 가 틀리면 되돌아옴이 그 비로 틀린다.**
- **단단한 구를 30 vol% 넘게 섞으면 커지지만 1.19 배까지다** (계산 · 읽음 · `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L32).
- **마찰이 되돌아옴을 잠근다**: 마찰 0.1 → 0.3 에서 놓은 뒤 상대밀도 84.2 → 85.9 % (계산 · 읽음 · `pycompact2025_dem_mpfem_workflow` L564, L566).
- **다이로 누르면 축 쪽이 더 부푼다**: 축을 먼저 빼면 옆의 2.4–7.0 배 (계산 · 읽음 · `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L31).

---

## b. 압력을 빼면 전도도와 접촉은 어떻게 되나

**답** — **전자가 이온보다 훨씬 많이 잃는다.**  다 누른 황화물 복합 양극을 빼지 않고 50 MPa 로 내리면 전자는 절반이 되고 이온은 그대로다.  2 MPa 까지 내리면 전자는 1/8–1/3, 이온은 0.6–0.9 배만 남는다.  한 번 풀었다가 다시 걸면 더 나쁘다.

### b-1. 복합 양극 — 짝지어 잰 첫 자료 (NCM82 3–5 µm : Li₆PS₅Cl = 70 : 30 wt · 탄소 없음 · 375 MPa 3 분)

값 = 375 MPa 로 누른 채를 1 로 둔 비 · 읽음 · 시료 2–3 개의 평균 (`schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L37, L48, L106).

| 길 = **내림** (빼지 않고 줄이며 잼 · L84) | 100 MPa | 50 | 10 | 2 | 자리 |
|---|---|---|---|---|---|
| 전자 · 복합 넷 | 0.74–0.76 | **0.52–0.56** | 0.23–0.35 | **0.13–0.31** | L174, L176, L178, L180 |
| 전자 · 활물질만 | 0.69 | 0.52 | 0.29 | 0.13 | L182 |
| 이온 · 복합 넷 | 0.99–1.09 | **0.99–1.06** | 0.77–1.00 | **0.58–0.86** | L184, L186, L188, L190 |

- 2 MPa 까지 뺐다가 50 MPa 를 **다시 걸면** 전자 −67 ~ −76 %, 이온 −15 ~ −23 % 다 (읽음 · L24, L25).  같은 압력에서도 길에 따라 전자가 두 배 다르다 (셈 · L28).
- 전자 쪽은 200 MPa 까지는 거의 안 줄고 100 MPa 아래에서 급히 준다 (L203).  까닭은 활물질끼리의 접촉 저항이다 (L26): 375 → 2 MPa 에 3.3–8.5 배가 된다 (셈 · L107).
- 겹침의 80 % 가 남는 접촉이라면 11 % 만 줄 것이다 (셈 · L504) → 활물질끼리의 접촉은 **열리거나 하중을 잃는다.**
- 조심: 2 MPa 근처에는 전극과의 접촉 저항이 섞였을 수 있다 (L40) · 카드도 "합격 기준이 아니다" 라고 적는다 (L529).

**손셈 하나 [셈]** — 활물질끼리의 접촉을 탄성 공으로 보면 접촉 반지름은 힘의 세제곱근을 따른다: 100 · 50 · 10 · 2 MPa 에 0.64 · 0.51 · 0.30 · 0.17.  위의 전자 값과 50 MPa 아래에서 맞는다.  반대로 **눌려 퍼진 전해질 접촉이 점착 없이 떨어진다고 셈하면 2 MPa 에 0.23 만 남는데 잰 이온은 0.58–0.86 이다** → 전해질 쪽은 눌린 면이 대부분 붙어 있는 것처럼 행동한다.  점착 없는 팔은 이온 길을 너무 많이 끊을 것이다.

### b-2. 전해질만 — 논문끼리 크게 갈린다

| 전해질 | 압력을 내린 길 | 전도도 | 꼴 | 자리 |
|---|---|---|---|---|
| Li₆PS₅Cl 펠릿 | 590 → 완전히 뺌 → 20 MPa | −8 % 쯤 | 잼 | `kutsch2026_springback_predensified_sulfide_se_binder_sheets_operation_pressure` L25 |
| Li₆PS₅Cl 네 크기 | 200–300 → 50 MPa | −24 ~ −57 % | 읽음 | `faka2026_particle_size_consolidation_strain_lpscl` L74 |
| Li₆PS₅Cl | 510 → 76 MPa | 거의 그대로 | 저자의 말 | `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` L29 |
| Li₆PS₅Br | 104 → 28 MPa | −19.7 % | 읽음 | `kodama2020_high_pressure_insitu_xct_sulfide_se_voxel_simulation` L149 |
| 75Li₂S·25P₂S₅ 유리 | 330 → 풀었다 다시 25 · 51 · 63 MPa | 저항 2.31 · 1.26 · 1.02 배 | 읽음 · 펠릿 하나 | `yamamoto2020_operating_pressure_volume_variation_si_graphite_nmc_full_cell` L24 |
| Li₆PS₅Cl (120 MPa 로 누름) | 55 → 7 · 1.5–1.8 MPa | −33 ~ −37 · −74 ~ −77 % | 읽음 | `palmer2026_soft_oxyhalide_garnet_hetero_electrolyte_contact_low_pressure_reservoir_free` L96 |
| Li₆PS₅Cl 찬 펠릿 | 0.12 ↔ 7.9 MPa | 16 배 차이 | 읽음 | `larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity` L26 |

→ 20 MPa 위에서는 0–57 %, 10 MPa 아래에서는 자릿수로 갈린다.  누른 압력 · 길 · 전극이 다 달라 한 줄로 세우지 않는다.

- **활물질만 놓았을 때도 두 논문이 반대다**: 한쪽은 "아주 낮은 압력이 아니면 거의 일정" (`miss2026_insitu_conductivity_porosity_pressure_compaction` L152), 다른 쪽은 50 MPa 에서 절반 (`schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L638).  활물질의 꼴과 미리 누른 정도가 달라 까닭은 모른다 [미확인].

### b-3. 접촉의 수와 넓이

| 무엇 | 놓은 뒤 남거나 준 것 | 꼴 · 조건 | 자리 |
|---|---|---|---|
| 소성 구 DEM · 부착이 아주 약함 · 기준 | 접촉 수 −48 ~ −63 % · −35 ~ −48 % | 셈 · 힘 0 까지 | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L161, L163 |
| 같은 식에 우리 전해질 값과 0.11–0.56 J/m² | 접촉 수 −16 ~ −35 % · 반지름 0.31–0.69 배 | 셈 | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L275 |
| 탄성 접촉 DEM (NCM 물성 · 400 MPa) | 이웃 수 9 → 4.2 | 읽음 | `yano2023_eepa_bimodal_size_plasticity_compression_dem` L197 |
| 아주 세게 붙은 구 DEM | 접촉 수 −1.0 ~ −2.3 % · 넓이 −2.5 ~ −7.5 % | 읽음 | `gonzalez2019_loading_unloading_contact_law_bonding_strength_die_compaction` L178, L180 |
| 납 알갱이 유한요소 · 붙음 10 · 1 J/m² | 넓이 −1.3 · −2.4 % · 안 붙으면 0 까지 준다 | 읽음 · 저자의 말 | `audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface` L29, L112 |
| 음극 DEM · 330 MPa 뒤 적층압 150 → 15 MPa | 넓이 0.52 배 | 읽음 | `so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation` L97 |

실물의 단면 (모두 놓은 뒤):

| 무엇을 봤나 | 어디 | 자리 |
|---|---|---|
| 흑연 + argyrodite, 400 MPa 를 뺀 단면: 틈의 86 % 가 활물질 경계, 전해질끼리는 7–14 %.  대부분 누르는 방향과 **직각으로 누워 있다**.  폭 0.1–0.7 µm | 읽음 · 뺄 때 생겼다는 직접 증거는 없음 | `lee2022_stack_pressure_crack_healing_binder_sei_graphite_sulfide_anode` L25, L26, L88, L465 |
| NMC622 + Li₃PS₄, 255 MPa 를 뺀 단면: 활물질 겉의 틈 가운데값 81 nm (47–138) | 읽음 | `perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage` L149 |
| 380 MPa 로 만든 양극: 활물질 겉의 31 % 가 빈틈, 19 % 가 다른 활물질 | 잼 (영상) | `minnmann2024_microstructure_porosity_visualization` L45 |
| ↔ 사이클 전 양극에서는 NCM 과 전해질이 **밀착해 있었다** | 영상 | `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` L25 |

---

## c. 계산에서 놓을 때의 점착을 어떻게 넣었나

**답** — 넣은 값이 0.01 에서 1200 J/m² 까지 다섯 자리 넘게 갈린다.  논문들이 같은 말을 하는 것은 셋이다: ① **누르는 과정은 점착을 거의 모른다** ② 점착은 **눌린 뒤에만** 준다 ③ 점착이 약하면 침대가 놓을 때 풀리거나 갈라진다.

### c-1. 누가 얼마를 어디에 넣었나

| 논문 | 값 · 단위 | 한 면 / 두 면 | 언제 · 어디에 | 놓을 때의 답 | 자리 |
|---|---|---|---|---|---|
| 소성 구 DEM (2003) | 0.01–50 J/m² (고름) | 두 면 함께 | 누를 때 0, 놓을 때만 · 모든 접촉 | 약하면 접촉을 절반 잃음 | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L28, L86, L446 |
| 붙은 구 DEM (2019) | 300 · 1200 J/m² (고름) | 두 면 함께 | 모든 접촉 | 세게 붙을수록 덜 되부푼다.  전해질의 값과는 한 자리에서 세 자리 다르다 | `gonzalez2019_loading_unloading_contact_law_bonding_strength_die_compaction` L96, L476, L479 |
| 납 알갱이 유한요소 (2024) | 1 · 10 J/m² × α (고름) | 두 면 함께 | **면 조각마다 겪은 가장 큰 압력** σ_max 로 α = σ_max/(p₀ + σ_max) · 떨어지면 α = 0 | 누른 끝 응력은 1 % 만 다름 · 당기는 세기는 14 배 | `audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface` L27, L86, L134, L166, L168, L305, L307, L308 |
| 정제 DEM (2025) | 900 J/m² (파괴 인성에서 셈) | 파괴 에너지 | "눌린 뒤에만 붙을 수 있다" | 줄이면 남는 옆 압력이 준다 · 아주 줄이면 정제가 갈라진다 | `zunker2025_dem_large_deformation_compaction` L278, L515, L523 |
| 전고체 DEM (2022) | 에너지 없음 — 눌린 자리가 새 평형 | – | 눌린 접촉은 놓아도 계속 붙어 있다 | – | `so2022_dem_contact_model_assb_compaction_sintering` L93 |
| 음극 DEM (2025) | 당김이 (경도 ÷ 3) × 넓이를 넘으면 떨어짐 | 세기 | 활물질 덩이의 붙은 자리 | – | `so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation` L105 |
| 두 가루 DEM (2024) | 일정한 끌림 1.05 × 10⁻⁵ N · 표면 에너지 0 (고름) | 힘 | 모든 접촉 | 실험보다 2–3 배 되돌아옴 | `yano2024_eepa_binary_mixture_plasticity_compression_dem` L36, L107 |
| 압연 DEM (2024) | 눌린 넓이를 따라 커지는 끌림 (고름) | 힘 | 바인더 겹 | 간극의 2.6–6.4 % | `sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` L29, L145 |
| 물질점법 (2018) | 당김 세기 하나 (식만 · 값도 시험도 없음) | 세기 | 노드를 나누는 모든 면 | 떼어도 힘이 줄면 다시 붙는다 | `nairn2018_mpm_generalized_contact_adhesion_frictional_heating` L24, L25, L31 |
| 물질점법 + 결합 (2023) | 0.11 · 0.43 · 5.31 J/m² 이면 끊기는 벌어짐 2.4 · 9.4 · 117 nm (카드가 우리 값으로 셈) | 두 면 | 다 가라앉은 뒤 한 번 심음 · 끊기면 끝 | 놓으며 떨어지는 것은 풀지 않음 | `guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone` L24, L29, L432, L433, L434 |

**"눌린 면만" 의 실측 받침** — 소성으로 눌린 접촉을 떼는 힘은 누른 힘의 제곱근으로 커진다 (`castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review` L101).  토너 알갱이에서 누른 힘 8 → 51 nN 에 떼는 힘 14.8 → 32 nN (읽음 · L69).

### c-2. 점착이 없거나 약하면 무엇이 잘못됐나

- 2D 구리 (점착 없음): 압력을 다 빼자 압분체 **바닥이 갈라졌다**.  저자는 "바인더가 없어서" 라고 적는다 (`zhou2019_mpfem_2d_copper_powder_die_compaction_release` L119).  금이 열리기 전 높이 +1.5 %, 열린 뒤 +3.8 % (읽음 · L116).
- 정제 DEM: 점착을 충분히 줄이면 정제가 깨진다 (`zunker2025_dem_large_deformation_compaction` L523).
- 전극 DEM: 집전체와의 점착이 없는 앞선 모형은 놓을 때 코팅이 들뜰 수 있다고 뒤 논문이 적는다 (`zhang2026_xct_dem_cathode_calendering_peel_calibration` L105).
- 우리 펠릿 DEM (점착 0): 되돌아옴 10.7 % (250 MPa) ↔ 실측 1.6–1.8 %, 옆 압력 190 → 0.2 MPa, 힘이 남은 접촉 44 % (`docs/reviews/w_ad_req04_pellet_unload_check_20261223/README.md` §1).
- 실물은 스스로 서고 당김을 버틴다: 찬 펠릿 굽힘 13.3–18.0 MPa (잼 · `perera2024_fracture_toughening_solid_electrolytes_thesis` L108).

### c-3. 0.28 J/m² 는 어디쯤인가

- 출처 = 계산한 입계 셋 가운데 하나 (두 면 함께): 0.11 · **0.28** · 0.56 (원자 계산 · `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes` L88, L89, L90).  깨끗하고 완전히 맞붙은 결정의 값이다.
- 찬 펠릿을 깨서 얻은 에너지는 5.31–6.15 J/m² 로 스무 배다 (잰 인성과 탄성률에서 셈 · `song2025_porous_argyrodite_modulus_fracture_toughness` L45, L46).
- 소성 구의 식에 0.11–0.56 을 넣으면 되돌아옴이 0.95–0.72 배로만 준다 (셈 · `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L275).
- 우리 펠릿 DEM 에서는 0.11 에서 5.0 J/m² 까지 바꿔도 되돌아옴이 10.4–11.7 % 로 그대로였다 (같은 README §3).  ⚠ **근거로 세지 않는다**: 그 접촉 법칙은 천천히 놓으면 점착이 일하지 못하는 결함이 있다고 같은 README 의 머리말이 적는다.  점착 0 의 줄만 선다.
- 납 논문의 기억 규칙 (α) 을 우리 항복 0.43 GPa 로 쓰면, 면이 받은 압력 0.3 · 1.3 GPa 에 α = 0.19 · 0.50 이다 [셈] → 실제로 걸리는 것은 0.05–0.14 J/m² 로 더 약해진다.
- ⇒ **"없음 ↔ 0.28" 은 약한 쪽 절반만 훑는다.**  위쪽 끝을 하나 더 둔다: 눌린 면이 끝까지 안 떨어지는 팔 (값을 고를 필요가 없다) 이 먼저고, 값을 꼭 쓰려면 펠릿에서 잰 5.3 이다.

### c-4. 물질점법에 점착을 넣을 때의 함정

- 닿은 적 없는 면도 노드를 나누면 붙는다 · 떼는 데 드는 일이 표면 에너지가 아니라 세기 × 칸 크기로 정해질 수 있다 (`nairn2018_mpm_generalized_contact_adhesion_frictional_heating` L526, L527).  이력이 없어 결합의 끊김을 못 준다 (`nairn2013_mpm_imperfect_interfaces_multimaterial_traction_normals` L19).
- **0.28 J/m² 가 끊기는 벌어짐은 6 nm 쯤 = 12 칸 격자의 0.07 칸이다** [셈 · 세기 91 MPa 로].  우리 접촉 규칙이 틈을 재는 오차 (0.05–0.23 칸 · `docs/reviews/suyoung_3d_engine_v2_20261222/notes.md` 의 '눌린 침대 속의 겉면 거리' · `EV2A-14`) 와 같거나 작다 → 벌어진 거리로 끊는 규칙은 풀리지 않는다.  접촉마다 힘 (또는 에너지) 으로 끊는다.
- 판을 빨리 떼면 점착이 파동에 묻힌다: 판 속도가 파속의 0.01 배면 흔들림이 262 MPa 다 (셈 · `nairn2018_mpm_generalized_contact_adhesion_frictional_heating` L525).
- 결합을 심는 때 (처음 닿을 때 · 가장 세게 눌렸을 때 · 다 푼 뒤) 에 따라 답이 달라지므로 셋을 견주라고 카드가 권한다 (`guilkey2023_mpm_cohesive_zones_bonded_grains_sandstone` L504).  우리에게 맞는 것은 "가장 세게 눌렸을 때" 다.

---

## d. 실제 프레스는 얼마나 붙들고, 그동안 얼마나 더 변하나

**답** — 실험실은 1 분에서 15 분 붙든다.  그 뒤로 더 오래 두면 기공이 0–4 %p 더 준다.  **상온에서 가루를 누를 때의 첫 1 분을 잰 논문은 없다** (`hayashi2026_wip_holding_time_ncm111_lpscl_cathode_void_xct_eis` L267).

### d-1. 붙드는 시간 (고른 조건)

| 시간 | 무엇 · 압력 | 자리 |
|---|---|---|
| 1 분 미만 | 흑연 + argyrodite · 400 MPa | `lee2022_stack_pressure_crack_healing_binder_sei_graphite_sulfide_anode` L76 |
| 2 분 | 전해질 펠릿 · 110–440 MPa | `cho2026_pore_network_homogeneity_powder_compacted_se_separator` L110 |
| 3 분 | 전해질 펠릿 50–370 MPa · 복합 양극 375 MPa | `doux2020_pressure_effects_sulfide_se_jmca` L21 · `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L106 |
| 5 분 | 전해질 300 MPa · 시트 590 MPa | `larson2025_hot_pressing_argyrodite_low_stack_pressure_conductivity` L58 · `kutsch2026_springback_predensified_sulfide_se_binder_sheets_operation_pressure` L322 |
| 10 분 | 양극까지 375 MPa | `zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode` L127 |
| 15 분 | 전해질 500 MPa | `vazquezmercado2026_granular_creep_strain_rate_lpscl_separator_dem_xct` L122 |

### d-2. 붙드는 동안의 변화

| 무엇 | 변화 | 꼴 · 믿을 만한가 | 자리 |
|---|---|---|---|
| 비정질 Li₃PS₄ · 255 MPa · 10 분 → 15 시간 | 무게로 잰 기공 15.2 ± 1.2 → 11.6 ± 1.2 % · 영상 기공은 10.5 → 10.0 % | 잼 · 펠릿끼리의 차이와 못 가름 | `perrenot2024_amorphous_li3ps4_room_temperature_sintering_pressure_hold_time_fibsem` L101, L102 |
| 같은 전해질의 복합 양극 · 255 MPa · 10 분 → 15 시간 | 기공 20.2 → 16.7 % · 활물질을 덮은 몫 25 → 76 % | 잼 · 상자 하나씩 · 시간 탓이라고 못 박을 수 없음 | `perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage` L22, L112 |
| Li₆PS₅Cl · 510 MPa · 30 분 | 전도도 그대로 · CT 에서는 치밀화가 이어짐 | 잼 | `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` L148 |
| Li₆PS₅Cl · 500 MPa · 15 분 → 2 시간 | 전도도에 큰 변화 없음 | 잼 · 값 하나씩 | `vazquezmercado2026_granular_creep_strain_rate_lpscl_separator_dem_xct` L29 |
| 복합 양극 시트 · 150 °C · 1 · 60 · 300 · 1800 초 | 빈틈 비 0.029 · 0.019 · 0.010 · 0.019 · 용량 이득의 94 % 가 60 초 안 | 읽음 · **데운 것** | `hayashi2026_wip_holding_time_ncm111_lpscl_cathode_void_xct_eis` L24, L25 |
| Li₆PS₅Cl 을 뾰족한 탐침으로 누른 채 120 초 | 깊이 350 → 500 nm 쯤 | 잼 · 알갱이 하나의 일 | `var2026_sulfide_se_mechanical_properties_local_indentation_pellet` L140 |
| 황화물 유리 · 20 · 65 초 | 깊이 +7.9 · +11.4 % | 읽음 | `athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation` L26 |

### d-3. 시간을 모르는 모형이 못 보는 것

1. **더 눌리는 몫** — 속도가 25 배 다르면 기공 1 %p, 1,200 배면 2 %p 쯤이다 (셈 · 뒤의 것은 잰 구간 밖 · `vazquezmercado2026_granular_creep_strain_rate_lpscl_separator_dem_xct` L431).  유동 응력은 속도 열 배에 5–11 % 만 바뀐다 (셈 · `herbert2024_oxysulfide_glass_se_nanoindentation_length_scale_rate_creep` L25).  이 몫은 단계 ③ 에서 맞춘 항복에 이미 섞여 있다.
2. **붙들수록 세지는 붙음** — 토너에서 10 분 → 하루에 당기는 세기가 1.86 배다 (읽음 · `castellanos2005_interparticle_forces_bulk_behaviour_dry_fine_powders_review` L70).
3. **판을 멈춘 채 응력이 풀리는 것** — 황화물에서 이것을 잰 시험은 찾지 못했다 (`athanasiou2022_sulfide_glass_rate_dependent_viscoplastic_indentation` L27).  우리 침대가 멈춘 뒤 응력이 줄면 재료가 아니라 자리바꿈이나 셈의 일이다.  계산에서도 0.02 초 멈춘 동안 힘이 6–26 % 준 예가 있다 (읽음 · `yano2023_eepa_bimodal_size_plasticity_compression_dem` L34).
4. **놓는 속도** — 다 누른 펠릿을 한 번 더 살짝 눌렀다 뺄 때, 천천히 하면 전도도 1.60, 빨리 하면 1.05 mS/cm 다 (하지 않으면 1.34 · 잼 · `vazquezmercado2026_granular_creep_strain_rate_lpscl_separator_dem_xct` L27).  까닭은 모른다.  "놓는 속도는 상관없다" 고 쓰지 않을 근거다.

---

## e. 물질점법에서 놓을 때의 가짜 틈 · 가짜 붙음

**답** — **소성 알갱이를 눌렀다 놓으며 떨어지는 것을 물질점법으로 풀어 정답과 견준 논문은 없다** (카드 넷을 훑은 결론 · `nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` L389).  점착 · 압밀 · 되튈 때의 분리를 한꺼번에 갖춘 선례도 없다 (`nairn2018_mpm_generalized_contact_adhesion_frictional_heating` L681).  단계 5 는 이 셋을 처음 이어 붙이는 일이라 시험을 우리가 만들어야 한다.

(크기는 모두 계산이고, 칸으로 적은 수는 그림에서 읽은 것이다)

| 무엇이 잘못되나 | 크기 | 놓기 시험이 있나 | 자리 |
|---|---|---|---|
| 속도만 보면 너무 일찍 닿는다 | 0.93–1.43 칸 · 겉면 점으로 재면 0.01 칸 안 · 밀도 기울기로는 0.01–0.28 칸 (납작한 면) | 없음 (누르거나 때리는 시험뿐) | `nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` L24, L25, L28 |
| 틈만 보고 판정하면 멀어지는 노드가 서로 당긴다 | 크기 없음 | – | `nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` L29 |
| 멀어지자마자 놓으면 쌓인 탄성 에너지를 못 돌려받는다 → 응력이 압축인 동안은 붙들고 0 이 되면 놓는다 | 고치기 전에는 에너지가 조금 늘었다 | 공 하나가 벽에 되튐 | `bardenhagen2001_mpm_improved_contact_granular_stress_waves` L69 |
| 재료가 다르고 한쪽이 소성이면 두 물체가 서로 다른 때에 놓인다 | 크기 없음 | – | `bardenhagen2001_mpm_improved_contact_granular_stress_waves` L22 |
| 속도장이 하나면 가까워진 뒤 떨어지지 못한다 | 추가 단계가 있어야 떨어진다 | 물체 둘 · 탄성 · 충돌 | `tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact` L27, L33, L276 |
| 한 노드에 셋 이상 만나면 짝마다 풀 수 없다 | 그런 노드가 10–25 % | – | `nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` L33, L178 |
| 응력은 맞는데 **접촉 넓이는 격자를 따라 계속 준다** | 응력 2 % 안 ↔ 넓이 −23 % (수렴 안 함 · 읽음) | 누르기만 · 물질점법이 아니라 유한요소 · 속이 빈 구 | `demirtas2021_mpfem_hollow_sphere_die_compaction` L357, L358, L362 |

**우리 쪽에서 이미 잰 것** — 공 둘을 눌렀다 떼면 넣은 일의 97.9 % 가 돌아오고 당기는 힘이 없다 · 납작해진 전해질이 떨어졌다 다시 닿을 때 0.21–0.23 칸 일찍 민다 (`docs/reviews/suyoung_3d_engine_v2_20261222/notes.md` 의 V5 줄 · `EV2A-14`) · 속도장 하나로 풀면 되돌아옴이 19–20 % 작게 나온다 (2D · `docs/reviews/suyoung_planA_step1_unload_u7u8_20261202/results.md` §1-1).

**크기 감각** — 실물에서 잰 활물질 겉의 틈 81 nm (`perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage` L149) 는 우리 격자 한 칸 (12 칸이면 83 nm · 8 칸이면 125 nm [셈]) 이다.  놓은 뒤에 읽는 틈은 **누른 채의 틈 분포를 뺀 값**으로만 말한다.

**먼저 할 시험 넷** (카드가 권한 것을 우리 순서로)

1. 납작한 덩이 둘을 닿게 하고 2 % 더 누른 뒤 같은 속도로 되돌린다: 응력이 0 이 되는 때 남은 당김과 틈 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` L420).
2. 같은 것을 소성 덩이로 — 정답은 유한요소 (`nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` L421).
3. 점착을 넣고 1 을 되풀이: 떼는 데 든 일 ÷ 넓이가 넣은 값인가, 8 칸과 12 칸에서 같은가.
4. 단단한 공이 무른 공을 누른 뒤 떼기 (활물질–전해질의 꼴): 두 물체가 같은 때 놓이는가 · 총에너지가 늘지 않는가.

---

## f. 단단한 알갱이의 하중 몫 — 누를 때와 놓은 뒤

**답** — 누를 때도 **잰 논문은 없다** (`zavaliangos2000_soft_hard_powder_mixture_static_cyclic_compaction` L25 · 새 논문 셋도 없다고 적는다 · 아래).  놓은 뒤의 몫은 정의가 무너진다: 나눌 바깥 하중이 0 에 가깝다.  계산 하나는 **무른 쪽이 더 많이 잃는다**고 한다.

| 언제 | 무엇 | 값 | 꼴 | 자리 |
|---|---|---|---|---|
| 누를 때 | 단단한 상 42 · 55 · 67 vol% 의 축 하중 몫 (탄성 · 모두 붙음) | 0.62 · 0.73 · 0.84 이상 | 셈 | `ohashi2020_stress_distribution_composite_electrode_sulfide_assb` L110, L111, L112 |
| 누를 때 | 39 · 52 vol% (탄성) | 0.64–0.68 · 0.77–0.78 | 셈 | `ohashi2021_am_youngs_modulus_ion_transport_voxel_fem_ct` L139, L140 |
| 누를 때 | 옆 ÷ 축 압력 | 0.56 → 0.67 (상대밀도 0.70 → 0.95) | 읽음 (DEM) | `martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem` L380 |
| **놓은 뒤** (3D 유한요소 · 단단 + 무름 금속 구 50 개쯤 · 200 MPa) | 구 가운데의 응력 | 단단 230 → 88 (−62 %) · 무름 180 → 36–40 MPa (**−78 %**) | 읽음 | `li2022_mpfem_3d_soft_hard_composite_compaction_vibration_unloading` L74, L122, L124, L126 |
| 놓은 뒤 (2D 구리) | 알갱이 평균 응력 | 361–379 → 257–273 MPa | 읽음 | `zhou2019_mpfem_2d_copper_powder_die_compaction_release` L120 |
| 놓은 뒤 (정제 실험) | 남은 옆 압력 | 11.5 · 31 MPa = 꼭대기의 0.10–0.12 배 | 잼 | `zunker2025_dem_large_deformation_compaction` L86 |
| 놓은 뒤 (NCM + 황산나트륨) | 끝까지 안 빠지는 응력 | 7.9 → 33.9 MPa (무른 가루가 많을수록 큼) | 읽음 | `yano2024_eepa_binary_mixture_plasticity_compression_dem` L36, L155 |
| 놓은 뒤 (양극 속 전해질의 라만 응력) | 0 MPa 에서 −0.67 GPa (인장 쪽) | **쓰지 않는다**: 셀마다 영점이 0.5 GPa 갈림 · 하중 몫 아님 | 읽음 | `zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode` L29, L210, L546 |

- **세는 법이 답을 정한다**: 같은 침대에서 굵은 알갱이의 몫이 0.10 (굵은–굵은 접촉만) · 0.37 (섞인 접촉을 반씩) · 0.60 (알갱이 안 평균 응력) 이다 (계산 · 읽음과 셈 · `sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric` L31).  알갱이 안 평균 응력이 제대로 된 정의다 (L29).  세 접촉 종류의 몫을 모두 적으라고 한다 (L34).
- 새 논문 셋도 하중 몫은 없다고 적는다: `cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem` L19 · `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L109 · `zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode` L29.
- 다이 벽이 잡은 채 하중만 뺀 것과 꺼낸 것은 따로 적어야 한다 (`li2022_mpfem_3d_soft_hard_composite_compaction_vibration_unloading` L135).  우리 침대는 옆이 주기라 앞쪽 (다이 안) 이다.

**손셈: 전해질이 먼저 빈다 [셈 · 다 붙은 탄성체로 놓은 어림]** — 놓을 때는 탄성이라, 줄어드는 하중의 75–85 % 를 활물질이 덜어 낸다 (위의 탄성 몫).  그런데 누른 채의 몫은 0.89–0.95 로 그보다 크다.  그러면 전해질의 세로 하중은 뚜껑이 0 에 닿기 훨씬 전, **240 에서 80 MPa 사이에 0 이 된다.**  그 아래에서는:
- 점착이 없으면 전해질 접촉이 열리고 활물질이 다 진다 (몫 → 1).
- 다 붙어 있으면 전해질이 **세로로 당겨진다** (0 MPa 에서 평균 30–140 MPa) — 찬 펠릿이 버티는 13–18 MPa 를 넘는다.  그러니 실물에서도 누르는 방향에 직각인 틈이 활물질 겉에 생길 것이다.  b-3 의 단면 (활물질 경계 86 % · 누운 틈) 과 방향이 맞는다.

---

## g. 어긋나는 논문 — 우리 선택에 맞서는 것

| 우리 선택 | 맞서는 논문 | 뜻 | 처분 |
|---|---|---|---|
| 점착 없는 팔을 한 끝으로 | 눌린 접촉은 놓아도 붙어 있다고 놓은 모형 (`so2022_dem_contact_model_assb_compaction_sintering` L93) · 잰 이온 전도도가 2 MPa 에서도 0.58–0.86 배 남음 (읽음 · `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L188, L190) · 소성 구의 식에 0.11–0.56 J/m² 를 넣어 셈한 손실 25–49 % ↔ 잰 것 8 % 쯤 (`martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L595) | 실물은 "없음" 보다 "붙음" 에 훨씬 가깝다 | "없음" 은 끝값으로만 부르고, 붙은 쪽 끝을 하나 더 둔다 |
| 0.28 J/m² 를 다른 끝으로 | c-3 의 넷 | 약한 쪽이다 | 〃 |
| 두 끝을 1.6 % 와 7.9 % 로 등록 | 활물질의 다이 안 값이 다른 두 곳에서 3.8 · 4 % 쯤 (읽음 · `yano2024_eepa_binary_mixture_plasticity_compression_dem` L157 · `horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties` L188) · 7.9 는 "위 끝 · 불확실" (`miss2026_insitu_conductivity_porosity_pressure_compaction` L334) | 위 끝이 두 배 높을 수 있다 | 7.9 는 표지를 달고 두되, 기대하는 위쪽은 4 % 로 적는다 |
| 복합체가 두 끝 사이라고 기대 | 받침: 섞은 가루가 두 끝 사이 (`berkenkemper2023_compressibility_descriptors_binary_mixtures_deformation` L125).  맞섬: 단단한 구를 많이 섞으면 1.19 배까지 커짐 (`martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L32) | 보장은 없다 | 사이가 아니어도 실패가 아니라고 미리 적는다 |
| 놓을 때 접촉이 많이 열린다 | 가루 전해질은 고체만큼만 늘어남 (`heck2026_densification_sulfide_se_binder_scalable` L143) · 전도도가 거의 그대로 (`korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` L29) · CT 에서 변화 없음 (`sakka2022_operando_xct_pressure_porosity_tortuosity_anisotropy_ncm111_lgps` L137) · 사이클 전에는 밀착 (`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` L25) | 전해질끼리는 거의 안 열릴 수 있다 | 접촉을 종류별로 따로 센다 |
| 한 번 누르고 한 번 놓기 | 눌렀다 뺐다를 되풀이하면 단단한 가루 40–80 vol% 에서 상대밀도가 0.043–0.075 더 높다 (실험 · 읽음 · `zavaliangos2000_soft_hard_powder_mixture_static_cyclic_compaction` L21) | 분리막을 먼저 누르고 양극을 다시 누르는 실제 순서는 "한 번" 이 아니다 | 우리 값은 "한 번 누른 침대" 라고 적는다 |
| 활물질은 안 깨진다 | 250 MPa 에서도 다결정이 깨짐 (`doerrer2021_single_crystal_nmc_lpscl_cathode_high_energy_density` L128) ↔ 누르는 힘에 깨졌다는 직접 증거 없음 (`cunez2026_secondary_nmc_fracture_strength_fabrication_pressure_cfd_dem` L25) | 깨지면 활물질 골격의 되돌아옴과 접촉이 준다 | "안 깨짐" 표지를 되돌아옴에도 단다 |
| 놓는 단계의 감쇠 0.05 | 감쇠가 되돌아온 기공을 +1.77 → +1.06 %p 로 줄임 (계산 · 읽음 · `morrissey2013_eepa_elastoplastic_adhesion_dem_iron_ore_fines_thesis` L176) · 접촉에 거는 감쇠는 힘을 떨게 해 접촉을 일찍 떼어 놓을 수 있음 (L181) | 답이 감쇠를 말할 수 있다 | 감쇠를 바꾼 짝을 반드시 넣는다 |
| 유지를 짧게 | 15 시간이면 기공 3.6 %p 더 줄고 덮은 몫이 세 배 (잼 · `perrenot2024_amorphous_li3ps4_room_temperature_sintering_pressure_hold_time_fibsem` L102 · `perrenot2023_nmc622_li3ps4_composite_electrode_pressing_time_fibsem_coverage` L112) ↔ 2 시간에 변화 없음 (`vazquezmercado2026_granular_creep_strain_rate_lpscl_separator_dem_xct` L29) | 문헌끼리 갈린다 | 유지의 몫은 말하지 않는다 |

---

## h. 미리 본 답 — 결과 전에 적는 숫자

### h-1. 우리가 이미 본 것 (문헌보다 먼저)

| 계산 | 되돌아옴 | 조심할 것 | 자리 |
|---|---|---|---|
| **새 접촉 규칙 · 작은 복합 침대** (NCM 4 + 전해질 24 · 6 칸 · 항복 0.30 · 전해질끼리 마찰 0 · 점착 없음) | 뚜껑이 30 MPa 일 때 **+1.8 %**, 3 MPa 일 때 **+2.7 %**, 마지막으로 하중을 진 때 **+3.6 %**.  기공 11.7 → 14.8 %.  전해질 겉면 가운데 이웃에 닿은 몫 0.546 → 0.489 | 알갱이 28 개 · 가장 성긴 격자 · **놓을 때 감쇠 0.05** (빼면 더 커질 수 있음).  10 % 아래에서 절반이 돌아온다 (a-6 의 43–56 % 와 맞음) | `docs/data/suyoung_3d_contact_rule_section_20261227/numbers.json` 의 `opening/new` · `panels/new_released` · `shape` |
| 옛 접촉 규칙 · 큰 침대 | +10.9 % | 가짜 틈이 있던 규칙 → 쓰지 않는다 | `docs/data/suyoung_3d_unload_section_20261221/README.md` §2 |
| 2D 원판 49 개 (탄소성) | 자유로움 3.8–3.9 · 늘 붙음 3.0–3.2 · 마찰 0 이면 5.1 % · **네 배 느리게 놓으면 3.8 → 4.8 %** | 2D | `docs/reviews/suyoung_planA_step1_unload_u7u8_20261202/results.md` §1 |
| 펠릿 DEM (전해질만 · 250 MPa · 항복 0.20 · 점착 0) | 10.4–10.7 % (네 배 느리게 놓아도 10.6 %) | 실측의 여섯 배 · 옆 압력이 밀어 올림 · 점착을 준 줄은 법칙의 결함 때문에 쓰지 않는다 | `docs/reviews/w_ad_req04_pellet_unload_check_20261223/README.md` §1, §3 |
| 전극 DEM (전해질을 18 배 무르게) 7 : 3 | 1 MPa 에서 14.1 % | 무르게 한 값이라 크다 | `docs/data/ps73_ub_return_20261125/README.md` |
| 옛 규칙 작은 침대의 감쇠 | 감쇠 0.05 이면 14.7 %, 없으면 36.4 % | **감쇠가 답을 두 배 넘게 바꾼 전례** | `docs/reviews/suyoung_3d_engine_v2_20261222/decisions_after_attack_20261223.md` §1 |

우리 두 계산이 같은 물음 (점착 없이 놓기) 에 3.6 % 와 10.7 % 로 세 배 다르게 답했다.  재료 · 항복 · 마찰 · 알갱이 꼴이 다 달라 까닭은 모른다.

### h-2. 예측 — 점착 없는 팔 (특별히 적지 않으면)

| 읽을 것 | 가운데 (폭) | 어떻게 나왔나 | 얼마나 믿나 |
|---|---|---|---|
| **두께 되돌아옴** 30 · 3 MPa · 떨어질 때 | **2 % (1–4) · 3 % (1.5–6) · 4 % (2–8)** | 새 규칙 작은 침대의 1.8 · 2.7 · 3.6 % 에 항복 0.43/0.30 (접촉 압력에 비례 · `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L24) 과 마찰 0 → 0.5 의 0.75 배 (우리 2D · `pycompact2025_dem_mpfem_workflow` L566 과 같은 방향) 를 곱하면 2.0 · 2.9 · 3.9 % [셈].  NCM + 무른 가루의 잰 값 2.9–3.8 % 와 같은 자리 (`yano2024_eepa_binary_mixture_plasticity_compression_dem` L157) | 폭 안에 들 확률 70 % 쯤.  아래로 벗어나기보다 위로 벗어나기 쉽다 (계산은 늘 크게 나왔고 (a-5), 바탕이 된 침대는 감쇠를 걸고 놓았다) |
| 0.28 J/m² 팔의 되돌아옴 | 점착 없는 팔의 0.8–1.0 배 (차이 1 %p 아래) | `martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L275 의 0.72–0.95 배 (유효 범위의 가장자리) | 보통 아래 |
| 끝까지 붙은 팔 | 2 % (0.8–3.2) | 고체만이면 0.3–0.45 % [셈] · 압밀체의 강성은 고체의 0.29–0.38 배 (`martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem` L26) → 1 % 안팎 · 우리 2D 는 자유로운 팔의 0.8 배 | 낮음 — 두 어림이 세 배 다르다 |
| **기공** | 3 MPa 에서 +2.3 %p (1–4.5) · 떨어질 때 +3 %p (1.5–6) | Δ기공 = (1 − 기공) × s/(1 + s) · 누른 채 기공 0.22 로 놓음 [셈].  견줄 끝: 전해질 +1.0 · 활물질 +5.9 %p (`miss2026_insitu_conductivity_porosity_pressure_compaction` L129, L135 [셈]) | 두께와 같음 (독립 아님) |
| **힘이 남은 접촉의 손실** (3 MPa) | 전해질끼리 −40 % (−20 ~ −60) · 겉면이 가까운가로 세면 −10 % (−5 ~ −20) 뿐 | −48 ~ −63 % (부착 거의 없음 · 힘 0) · −16 ~ −35 % (0.11–0.56 J/m²) (`martin2003_unloading_powder_compacts_springback_tensile_strength_dem` L161, L275) · 우리 펠릿 −56 % · 작은 침대의 닿은 겉면 −10 % | 보통 — **세는 법에 따라 네 배 다르다**: 두 가지를 다 적는다 |
| **활물질끼리의 접촉 반지름** (누른 채 = 1) | 50 MPa 에서 0.55 · 3 MPa 에서 0.22 (0.1–0.35) | 탄성 공 [셈].  잰 전자 전도도와 50 MPa 아래에서 맞음 (b-1) | 보통 이상 |
| 하중 몫 | 누른 채 0.95 (0.92–0.97 · 단계 ④ 의 예측) → 놓는 동안 1 쪽으로 오르고, 240–80 MPa 사이에서 전해질의 세로 하중이 0 이 된다.  붙은 팔에서는 **1 을 넘는다** | f 의 손셈 · 무른 쪽이 더 잃는다 (`li2022_mpfem_3d_soft_hard_composite_compaction_vibration_unloading` L126) | 방향은 보통 이상 · 압력은 낮음 |
| **옆 압력** (떨어질 때) | 점착 없음 0–3 MPa ↔ 붙은 팔 10–35 MPa | 우리 펠릿 0.2 MPa ↔ 정제에서 잰 11.5 · 31 MPa (`zunker2025_dem_large_deformation_compaction` L86) · 세게 붙은 구에서 누른 채의 0.21–0.44 배 (`gonzalez2019_loading_unloading_contact_law_bonding_strength_die_compaction` L194) | 보통 이상 — **점착 팔을 가르는 가장 좋은 값**이다 |
| 가로 금 · 뚜껑이나 바닥의 들뜸 | 점착 없는 팔에서 하나 이상 생긴다 | `zhou2019_mpfem_2d_copper_powder_die_compaction_release` L119 · 우리 판은 매끄럽다 | 낮음 |

**폭 밖이면 먼저 볼 것** — 8 % 넘음 → 감쇠 · 놓는 속도 · 가짜 틈 (옛 규칙이 10.9 % 였다) · 가로 금을 높이로 세지 않았는가.  1.5 % 아래 → 붙어 버린 것 (한 속도장처럼 도는 노드) · 유지 끝 압력이 300 MPa 였는가.

**속도를 정하는 손셈 [셈]** — 되돌아옴 4 % 를 파속의 0.0025 배로 놓으면 그동안 압력파가 침대를 16 번 지나간다.  마지막 2 % 동안은 여덟 번뿐이다.  30 MPa 아래에서 1/4 로 늦추면 서른두 번이 된다.  작은 침대에서 놓는 걸음은 누르고 붙든 걸음의 3.7 % 였으니 (2,234 ÷ 61,195) 네 배 늦춰도 +11 % 다.

**격자에 걸리는 것 [셈]** — 활물질끼리의 접촉 반지름은 누른 채 0.56 µm (12 칸 격자에서 7 칸 · 이웃 하나가 330 MPa × 지름² 을 다 준다고 놓은 탄성 공) 이지만 3 MPa 에서는 0.12 µm (1.5 칸) 이다 → 놓은 뒤의 활물질 접촉은 **칸을 세지 말고 힘에서 셈한다.**

### h-3. 견줄 값 — 결과 전에 고정할 것 (합격선이 아니라 옆에 놓는 값)

| 우리 값 | 견줄 값 | 길 · 상태 · 조심 | 자리 |
|---|---|---|---|
| 두께 되돌아옴 | 전해질 +1.62 · NCM + 무른 가루 +2.9–3.8 · 활물질 +3.8 · 4 쯤 · 7.90 % (불확실) | 다이 안 · 300 MPa 안팎 | a-1 |
| 접촉망으로 셈한 전자 전도도의 비 | 50 · 10 · 2 MPa 에 0.52–0.56 · 0.23–0.35 · 0.13–0.31 | **내림 길만** · 375 MPa 기준 · 탄소 없음 | b-1 |
| 접촉망으로 셈한 이온 전도도의 비 | 0.99–1.06 · 0.77–1.00 · 0.58–0.86 | 〃 | b-1 |
| 놓은 뒤 단면의 기공 | 11.8–14.9 % (375 MPa · 70 : 30) · 11 · 16 % (영상 · 뺀 뒤) | 영상 기공 · 분모가 다름 → 자릿수만 | `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` L105 · `jeong2024_operando_densification_chemomechanics_se_size_composite_cathode` L29 |
| 활물질 겉의 빈틈 몫 · 틈의 폭 · 방향 | 31 % · 81 nm (47–138) · 누르는 방향에 직각 | 전해질과 활물질이 다름 | b-3 |
| 남은 옆 압력 ÷ 꼭대기 압력 | 0.10–0.12 (정제) | 벽 마찰이 있는 다이 | `zunker2025_dem_large_deformation_compaction` L86 |

---

## 못 찾은 것

1. 황화물 복합 양극의 두께나 기공을 **같은 시료에서** 누른 채와 놓은 뒤로 잰 값 (982 편의 제목과 되돌아옴 관련 낱말로 찾음 · 저자 둘이 없다고 적음).
2. 놓은 뒤 활물질과 전해질 각각의 평균 응력을 잰 값 · 남은 옆 압력을 황화물에서 잰 값.
3. 황화물 알갱이 한 쌍을 눌렀다 떼는 힘 (탐침으로 펠릿 겉을 뗀 힘 22 nN 은 있으나 점착 입력으로 쓰지 말라고 카드가 적는다 · `dixit2022_afm_adhesion_lps_lpscl_pellet_polymer_composite_surfaces` L19, L23).
4. 상온에서 가루를 누를 때 첫 1 분의 변화 · 판을 멈춘 채 응력이 풀리는 곡선.
5. 물질점법으로 소성 알갱이를 눌렀다 놓은 계산과 그 정답.
