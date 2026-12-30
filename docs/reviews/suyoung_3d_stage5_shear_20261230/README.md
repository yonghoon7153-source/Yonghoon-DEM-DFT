# 단계 ⑤ 의 첫 물음 — 누르면서 옆으로 밀면 (전단 가압) 무엇이 달라지나

> 2026-12-30 · 문헌으로 먼저 생각한 메모 (등록 글이 아니다) · 1저자 12-29 *"ㅇㅇ 그러자"* (전단부터) · 결과 0 건 · 개발 자료.
> 12-30 아침에 고쳐 씀: 1저자 *"롤 프레싱 관련 litdb 다 들어갔어"* → 롤을 실제로 돌린 계산 · 건식 롤의 속도비 · 소성 입자를 여러 길로 누른 계산을 더 읽고 팔을 바꾸었다 (§'설계의 뼈대' 1 · 2 · 4).
> 물음 = 롤 프레싱이 1축 가압에 더하는 것 가운데 **전단**의 몫.  롤 전체는 그리지 않는다 (닿는 길이 약 2 mm ↔ 상자 20 µm).

## 문헌이 이미 답한 것

- **소성이 없는 공에서는 전단의 이득이 낮은 압력에만 있다.** 옆 속도를 누름 속도의 5 배로 해도 상대밀도가 1–10 MPa 에서 약 0.7 %p 오르고 20 MPa 위에서는 차가 없다 (`yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L8 · L51).  층으로 갈라진 활물질과 전해질은 섞이지 않고 (L9), 점착이 센 전해질 덩어리는 풀리지 않는다 (L34).
- **소성이 있어도 조밀해지면 누르는 길의 차가 작다.** 2D 소성 원판을 옆을 막고 누르나 옆으로 벌리며 누르나, 상대밀도 0.90–0.95 에서 축 응력의 차는 1–3 % 다.  0.84 에서는 0.21 ↔ 0.30 으로 벌어진다 (`procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density` L158 · L161 · L163).
- **평판과 롤은 같은 기공률이면 거의 같다.** 배위수 · 굴곡도 · 전자전도도가 기공률 0.20–0.40 에서 비슷하다 (`unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode` L8).  다만 접촉의 방향은 재지 않았고, 롤에서는 전단 · 옆 열림 · 넓이가 함께 바뀐다 (L450).

### 접촉의 방향 — 롤이면 눕나

- **롤로 누르면 접촉이 옆으로 눕는다.** 실제 크기의 롤 (반지름 10 cm) 을 돌린 DEM 에서 수직 접촉의 몫이 줄고 수평 접촉이 는다 (`sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` L165).  카드에 딸린 판독 곡선을 다시 읽으면 줄어든 양 (F′zz 0.027 → 0.011 · 롤에 닿은 접촉은 뺌) 의 87 % 가 롤이 누르는 동안 일어나고, 놓은 뒤의 몫은 13 % 다 [우리 산술].
- **그런데 평판으로 눌러도 눕는다는 계산이 둘 있다** (`du2025_dem_fem_force_chain_collector_damage_calendering` L218 · `ge2022_xct_initial_structure_dem_calendering_nmc333` L161).  거의 바뀌지 않는다는 것이 하나 있고 (`stershic2015_fabric_tensor_calendering_nmc_xct_dem` L162), 실제 압연한 전극의 X 선 CT 는 눕는 쪽이다 (L165).  롤 논문은 같은 모델의 평판 계산과 견주지 않고 '누르면 수직 접촉이 늘 것' 이라는 기대와 견주었다.
- 중심을 잇는 선이 높이와 함께 납작해지기만 해도 접촉은 눕는다: 높이가 0.8 배면 F′zz −0.06 · 0.6 배면 −0.12 [우리 산술 · 처음에 고르고 자리바꿈이 없을 때].  → **방향은 1축 팔을 뺀 차로만 말한다.**

### 실제 롤의 전단은 얼마나 되나 [우리 어림 · 판이 미끄러지지 않을 때]

| 공정 | 근거 | 전단 변형 |
|---|---|---|
| 같은 속도로 도는 마지막 압연 | 늘어남 0.7–2.1 % (`sonzogni2024_…` L137 부터 여섯 줄) × 닿는 길이 1.6–2.7 mm (L199) → 롤 겉면과 막이 1–7 µm 어긋났다가 가운데를 지나며 되돌아온다 | 0.02–0.14 |
| 건식 자립막을 만드는 롤 | 두 롤의 속도가 1.6 배 (`zhang2026_mixing_sequence_shear_speed_ptfe_fibrillation_dry_graphite_anode` L97) 에서 3.3–10 배 (`gyulai2023_dry_electrode_calender_powder_premixing_homogeneity` L87 · L89) 다르다 | 6 이상 (위쪽 끝 · 실제로는 미끄러져 준다) |

건식 롤의 선하중 230 N/mm (`gyulai2023_…` L191) 를 같은 닿는 길이로 나누면 85–150 MPa 다 (위쪽 어림 — 분말이 물려 들어가는 구간까지 세면 더 낮다).  곧 건식 전극은 **100 MPa 안팎이나 그 아래에서 크게 밀린 뒤, 더 높은 압력으로 치밀해진다** [어림 · 액체 전해질용 양극의 롤 조건].

### 등방

- **같은 시료 · 같은 압력에서 등방은 옆을 막은 1축보다 밀도가 4–6 % 높다** (상온 · 100–350 MPa · 뺀 뒤 · `agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification` L31).  우리 1축 (옆이 주기) 은 옆을 막은 쪽이다.
- 실물 시트는 옆 치수를 지키는데, 세 방향으로 똑같이 줄이면 다른 계산이 된다 (`agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification` L52 · L449).
- 옆 경계를 넣는 법 = 침대 둘레에 무른 막을 두르고 바깥 겹에 면에 수직으로 압력을 건다 (2D · 막 두께 ≈ 작은 알갱이 지름의 1/4 · `shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial` L48).  이 논문의 "이축 전단" 은 판을 옆으로 끄는 것이 아니라 옆 압력이 일정한 압축이다 (L49).

## 우리가 새로 낼 수 있는 것

300 MPa 에서 **소성이 있는** 전해질에 전단을 걸면 접촉 넓이와 접촉 방향이 바뀌는가 — **같은 모델 · 같은 침대의 1축을 뺀 차로**.  위 계산들은 단단한 공이거나 (Sonzogni · Unnikrishnan · Du · Ge) 탄성 공이거나 (Yoshitomi) 2D 이고 (Procopio), 1축과 전단을 나란히 놓고 방향을 잰 것은 없다.

## 설계의 뼈대 (값은 등록 때 정한다)

1. **팔 넷**: ① 1축 300 MPa (미끄러운 판 · 기준) · ② **약 100 MPa 에서 전단 1 → 300 MPa 까지 1축** (건식 자립막을 만든 뒤 치밀하게 하는 차례 · 더 낮은 압력도 볼지는 등록 때 정한다) · ③ 거친 판 1축 (전단 0 = 판 마찰만의 몫) · ④ 300 MPa 에서 전단 0.1 (같은 속도 압연의 위쪽).  등방은 그다음에 두 가지로 (세 방향 같은 압력 · 옆 치수를 지킨 등방).
2. **판이 전단을 넘길 수 있는지부터 본다.**  침대를 통째로 밀려면 판이 넘겨야 하는 전단 응력은, 내부 마찰각 35.7° (`liu2025_undecanethiol_surface_lubrication_densification_lpscl_pellet_porosity` L27 · 수 kPa 에서 잰 값) 이면 압력의 0.72 배이고, 높은 압력에서는 전해질의 전단 항복 (0.426 ÷ √3 = 0.246 GPa) × 고체 몫이 그 위를 막는다 → 100 MPa 에서 0.07 · 300 MPa 에서 약 0.22 GPa [우리 산술].  지금 도구의 판은 0.14 GPa 까지만 확실히 넘긴다 (`docs/data/suyoung_3d_shear_dev_20261230/README.md` '쓰기 전에 알 것' 2) → ② 는 되고, 300 MPa 에서 크게 미는 팔은 판이 먼저 미끄러질 수 있다.  그래서 ④ 는 작은 전단만 걸고, 층의 속도 단면으로 침대가 실제로 밀렸는지 확인한다.
3. **전단의 세기는 속도비가 아니라 층이 받은 전단 변형과 응력비 (전단 ÷ 수직) 로 적는다.**  처음 밀도가 다르면 같은 속도비라도 받은 전단이 다르다 (`yoshitomi…` L50 의 식).
4. **재는 것**: 기공률 · 활물질의 하중 몫 · 전해질의 소성 변형 · 피복 · 두께 방향과 옆 방향의 이온전도도 비 · 층의 속도 단면 · **접촉의 방향**.  방향은 누른 채와 놓은 뒤를 따로, 판에 닿은 접촉은 넣은 것과 뺀 것을 따로 낸다.  전단의 표시는 1축에서 대칭 때문에 0 이어야 하는 x–z 성분과 x − y 차에서 읽는다.
5. **같은 압력에서 · 같은 기공률에서 둘 다 견준다.**  하나만 보면 결론이 반대로 읽힌다.
6. **압력은 두 줄로** (판의 힘 ÷ 넓이 · 침대 안의 평균 응력) 적고 1축에서 둘이 맞는 것부터 보인다.
7. 침대 셋 넘게 (되풀이 없는 차 1–16 % 는 읽을 수 없다 · `unnikrishnan…` L454).
8. **믹싱 논문과 잇는 시험**: 전해질 덩어리 하나를 섞인 침대에 놓고 1축 ↔ 전단 뒤 1축으로 눌러, 덩어리가 풀리는지 본다.  풀리지 않으면 뭉침은 믹싱에서 다뤄야 한다는 말이 선다.

**도구에 더할 것** — `scripts/suyoung_3d_shear_dev.py` 는 목표 압력에 닿은 뒤에만 밀고 그대로 유지로 간다.  ② 를 하려면 '밀고 나서 다시 누르기' 단계가 있어야 한다 (시험 먼저).

## 근거 논문
논문 가지 판 `d704a40fd` · 읽은 카드 = 위의 열한 편 (전단 · 롤 여덟 · 등방과 옆 경계 둘 · 내부 마찰각 하나)

| 우리가 고른 것 | 값 | 문헌 (값 · 조건 · 논문) | 판정 · 할 일 |
|---|---|---|---|
| 전단을 거는 법 | 주기 상자 · 위판을 아래와 옆으로 | 같은 짜임 (`yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L50) · 롤을 그리지 말고 전단을 조절 변수로 (`unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode` L450) | 맞음 |
| 전단을 거는 압력과 차례 | 약 100 MPa 에서 민 뒤 300 MPa | 건식 롤의 선하중 230 N/mm (`gyulai2023_dry_electrode_calender_powder_premixing_homogeneity` L191) ÷ 닿는 길이 1.6–2.7 mm (`sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` L199) = 85–150 MPa (위쪽 어림) | 범위 안 |
| 전단의 양 | 1 과 0.1 | 속도비 5 가 1.5 → 1.8 g/cm³ 에서 0.91 (`yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L50) · 실제 롤은 위 표의 어림 | 범위 안 |
| 판과 입자의 마찰 | 두 값으로 | 두 논문 모두 적지 않음 (`yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L52) · 건식 롤 논문도 벽 마찰은 재지 않음 | 근거 없음 — 두 값으로 감도를 본다 |
| 전단을 읽는 성분 | x–z 성분 · x − y 차 | 서랍에 전단한 침대의 x–z 성분을 낸 논문이 없음 (찾은 낱말: off-diagonal · 주축 · 비대각) | 근거 없음 — 작은 침대의 1축에서 0 인지 먼저 본다 |

**우리가 이미 본 것** — 찾았지만 없음 — 찾은 낱말: 전단 · shear · 판 마찰.  지금까지의 침대는 모두 판이 미끄러운 1축이다.
**어긋나는 논문** — 전단이나 롤을 더해도 같은 기공률에서 구조가 거의 같다: `yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L51 · `unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode` L48.  접촉이 눕는 것은 롤만의 일이 아니다: `du2025_dem_fem_force_chain_collector_damage_calendering` L218 · `ge2022_xct_initial_structure_dem_calendering_nmc333` L161.
**미리 본 답** — 300 MPa 의 기공률 차는 1 %p 아래 (소성 원판도 조밀해지면 차가 작다).  접촉의 방향은 ② 에서 x–z 성분이 1축의 흔들림 밖으로 나오고, ④ 는 흔들림 안일 수 있다.  피복은 ② 에서 는다 — 건식 전극 67 % ↔ 펠릿 31 % 라는 실험이 있지만 바인더와 용매가 함께 달라 크기는 옮기지 않는다 (`lee2024_shear_force_dry_process_cathode_coverage` L26).  기공률이 2 %p 넘게 갈리면 전단이 아니라 판 근처의 미끄러짐부터 의심한다.
