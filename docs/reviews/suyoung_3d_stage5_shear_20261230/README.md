# 단계 ⑤ 의 첫 물음 — 누르면서 옆으로 밀면 (전단 가압) 무엇이 달라지나

> 2026-12-30 · 문헌으로 먼저 생각한 메모 (등록 글이 아니다) · 1저자 12-29 *"ㅇㅇ 그러자"* (전단부터) · 결과 0 건 · 개발 자료.
> 12-30 아침에 고쳐 씀: 1저자 *"롤 프레싱 관련 litdb 다 들어갔어"* → 롤을 실제로 돌린 계산 · 건식 롤의 속도비 · 소성 입자를 여러 길로 누른 계산을 더 읽고 팔을 바꾸었다 (§'설계의 뼈대' 1 · 2 · 4).
> 12-30 낮에 다시 고침: 두 반박 창의 지적 (`docs/reviews/rebuttal_compare_mpm3d_base_20261230.md`) 과 새 카드 Schreiner 2023 을 넣었다 (접촉 방향의 뜻 · 어림 셋 · 팔 넷 · 판).
> 물음 = 롤 프레싱이 1축 가압에 더하는 것 가운데 **전단**의 몫.  롤 전체는 그리지 않는다 (닿는 길이 약 2 mm ↔ 상자 20 µm).

## 문헌이 이미 답한 것

- **소성이 없는 공에서는 전단의 이득이 낮은 압력에만 있다.** 옆 속도를 누름 속도의 5 배로 해도 상대밀도가 1–10 MPa 에서 약 0.7 %p 오르고 20 MPa 위에서는 차가 없다 (`yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L8 · L51).  층으로 갈라진 활물질과 전해질은 섞이지 않고 (L9), 점착이 센 전해질 덩어리는 풀리지 않는다 (L34).
- **소성이 있어도 조밀해지면 누르는 길의 차가 작다.** 2D 소성 원판을 옆을 막고 누르나 옆으로 벌리며 누르나, 상대밀도 0.90–0.95 에서 축 응력의 차는 1–3 % 다.  0.84 에서는 0.21 ↔ 0.30 으로 벌어진다 (`procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density` L158 · L161 · L163).
- **평판과 롤은 같은 기공률이면 거의 같다.** 배위수 · 굴곡도 · 전자전도도가 기공률 0.20–0.40 에서 비슷하다 (`unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode` L8).  다만 접촉의 방향은 재지 않았고, 롤에서는 전단 · 옆 열림 · 넓이가 함께 바뀐다 (L450).

### 접촉의 방향 — 롤이면 눕나

- **롤로 누르면 접촉이 옆으로 눕는다.** 실제 크기의 롤 (반지름 10 cm) 을 돌린 DEM 에서 수직 접촉의 몫이 줄고 수평 접촉이 는다 (`sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` L165).  카드에 딸린 판독 곡선을 다시 읽으면 줄어든 양 (F′zz 0.027 → 0.011 · 롤에 닿은 접촉은 뺌) 의 87 % 가 롤이 누르는 동안 일어나고, 놓은 뒤의 몫은 13 % 다 [우리 산술].
- **그런데 평판으로 눌러도 눕는다는 계산이 둘 있다** (`du2025_dem_fem_force_chain_collector_damage_calendering` L218 · `ge2022_xct_initial_structure_dem_calendering_nmc333` L161).  거의 바뀌지 않는다는 것이 하나 있고 (`stershic2015_fabric_tensor_calendering_nmc_xct_dem` L162), 실제 압연한 전극의 X 선 CT 는 눕는 쪽이다 (L165).  롤 논문은 같은 모델의 평판 계산과 견주지 않고 '누르면 수직 접촉이 늘 것' 이라는 기대와 견주었다.
- 평판에서 눕는 셋째 계산이 있다 (`song2025_insitu_ct_dem_cathode_calendering_nominal_stress_breakage` L227 · 50 % 압축에서 F_zz 0.263).  Du 는 F′zz 가 준 것을 원문이 '수직으로 선다' 고 풀이해 부호가 어긋나고 (L219), Ge 의 방향에는 바인더로 이은 쌍이 들어 있다 (L161).
- 실물 롤 (반지름 200 mm) 의 9 mm 조각을 굴린 계산은 미끄럼 없는 구름이라 거의 곧게 누르는 것과 같고, 전단 · 미끄럼 · 접촉 방향을 재지 않았다 (`schreiner2023_dem_roll_section_calendering_nmc622_roll_gap` L9 · L55 · L107 · L239).
- **무엇의 방향인지부터 정해야 한다 (두 창의 지적 · 맞다).**  단단한 공의 계산은 **중심을 잇는 선**의 방향을 쟀다: 높이가 0.8 · 0.6 배로 줄기만 해도 그 선은 F′zz −0.06 · −0.12 로 눕는다 [산술].  그러나 같은 변형에서 **납작해진 접촉면의 법선**을 넓이로 재면 +0.08 · +0.20 으로 선다 [두 창이 따로 셈].  실제로 황화물 복합양극을 누른 채 찍은 X 선에서는 활물질의 위아래 면이 전해질과 붙고 옆면이 빈 곳과 닿는다 (`sakka2022_operando_xct_pressure_porosity_tortuosity_anisotropy_ncm111_lgps` L27 · L82 · LGPS · 100 MPa 까지 · 단면을 보고 적은 글).  무른 입자를 누른 계산도 누른 방향으로 1.3–1.5 배 세다 (`audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface` L28).  → 우리 침대에서는 **셋을 함께** 낸다 (아래 4), 그리고 1축 팔을 뺀 차로만 말한다.

### 실제 롤의 전단은 얼마나 되나 [우리 어림 · 판이 미끄러지지 않을 때]

| 공정 | 근거 | 전단 변형 |
|---|---|---|
| 같은 속도로 도는 마지막 압연 | 늘어남 0.7–2.1 % (`sonzogni2024_…` L137 부터 여섯 줄) × 닿는 길이 1.6–2.7 mm (L199) → 롤 겉면과 막이 1–7 µm 어긋났다가 가운데를 지나며 되돌아온다 (중립점이 가운데이고 늘어남이 고를 때 = 곱의 1/8 · 중립점이 출구로 치우치면 네 배까지) | 0.02–0.14 (치우치면 0.56 까지) |
| 건식 자립막을 만드는 롤 | 두 롤의 속도가 1.6 배 (`zhang2026_mixing_sequence_shear_speed_ptfe_fibrillation_dry_graphite_anode` L97) 에서 3.3–10 배 (`gyulai2023_dry_electrode_calender_powder_premixing_homogeneity` L87 · L89) 다르다 | 닿는 길이 ÷ 두께에 달렸다: 속도비 1.6 이면 4–8, 3.3–10 이면 17–55 (미끄러지지 않을 때의 위쪽 끝) |

건식 롤의 선하중 230 N/mm (`gyulai2023_…` L191) 를 같은 닿는 길이로 나누면 85–150 MPa 지만, 그 길이는 이미 만든 막을 누를 때의 것이다.  분말을 무는 두 롤이면 닿는 길이가 3–10 mm 라 **23–73 MPa** 다 [agy 셈 · 두께 변화 0.1–1 mm].  곧 건식 전극은 **수십 – 100 MPa 에서 크게 밀린 뒤, 더 높은 압력으로 치밀해진다** [어림 · 액체 전해질용 양극의 롤 조건].

### 등방

- **같은 시료 · 같은 압력에서 등방은 옆을 막은 1축보다 밀도가 4–6 % 높다** (상온 · 100–350 MPa · 뺀 뒤 · `agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification` L31).  우리 1축 (옆이 주기) 은 옆을 막은 쪽이다.
- 실물 시트는 옆 치수를 지키는데, 세 방향으로 똑같이 줄이면 다른 계산이 된다 (`agrawal2026_uniaxial_vs_isostatic_pressing_nmc811_lpscl_bilayer_densification` L52 · L449).
- 옆 경계를 넣는 법 = 침대 둘레에 무른 막을 두르고 바깥 겹에 면에 수직으로 압력을 건다 (2D · 막 두께 ≈ 작은 알갱이 지름의 1/4 · `shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial` L48).  이 논문의 "이축 전단" 은 판을 옆으로 끄는 것이 아니라 옆 압력이 일정한 압축이다 (L49).

## 우리가 새로 낼 수 있는 것

300 MPa 에서 **소성이 있는** 전해질에 전단을 걸면 접촉 넓이와 접촉 방향이 바뀌는가 — **같은 모델 · 같은 침대의 1축을 뺀 차로**.  위 계산들은 단단한 공이거나 (Sonzogni · Unnikrishnan · Du · Ge) 탄성 공이거나 (Yoshitomi) 2D 이고 (Procopio), 1축과 전단을 나란히 놓고 방향을 잰 것은 없다.

## 설계의 뼈대 (값은 등록 때 정한다)

1. **팔 넷이 같은 압력 · 같은 시간을 밟는다** (12-30 낮 고침 — 앞의 안은 길이 저마다 달라 전단의 부호도 정하지 못했다): 100 MPa 에서 머묾 → 300 MPa → 머묾.  ① 미끄러운 판 · 밀지 않음 · ② 거친 판 · **100 MPa 에서 머무는 동안 전단 1** · ③ 거친 판 · 밀지 않음 · ④ 거친 판 · 300 MPa 에서 머무는 동안 전단 0.1.  → 거칠기의 몫 = ③ − ①, 낮은 압력에서 민 몫 = ② − ③, 높은 압력에서 민 몫 = ④ − ③.  수를 늘리지 않고 셋이 갈린다.  첫 압력을 50 으로 할지 100 으로 할지는 등록 때 정한다.  등방은 그다음에 두 가지로 (세 방향 같은 압력 · 옆 치수를 지킨 등방).
2. **판이 전단을 넘길 수 있는지부터 본다.**  침대를 통째로 밀려면 판이 넘겨야 하는 전단 응력은, 내부 마찰각 35.7° (`liu2025_undecanethiol_surface_lubrication_densification_lpscl_pellet_porosity` L27 · 수 kPa 에서 잰 값) 이면 압력의 0.72 배이고, 높은 압력에서는 전해질의 전단 항복 (0.426 ÷ √3 = 0.246 GPa) × 고체 몫이 그 위를 막는다 → 100 MPa 에서 0.07 · 300 MPa 에서 약 0.22 GPa [우리 산술].  지금 도구의 판은 0.14 GPa 까지만 확실히 넘긴다 (`docs/data/suyoung_3d_shear_dev_20261230/README.md` '쓰기 전에 알 것' 2) → ② 는 되고, 300 MPa 에서 크게 미는 팔은 판이 먼저 미끄러질 수 있다.
   **고침 (12-30 낮 · agy P1)**: 300 MPa 에서는 거친 판이 미끄러지지 않아도 마지막 한 칸만 밀리고 침대는 거의 밀리지 않는다 (뚜껑을 0.08 밀어도 침대 0.008).  → **판과 침대 사이에 얇은 활물질 판 (탄성 · 3 칸) 을 끼우고 그 마찰을 1 로 둔다** (✅ 1저자 12-30 *"권고대로"* · 네 팔 모두에 같은 판).  작은 시험 (전해질 한 덩어리 · 6 칸 · 약 350 MPa) 에서 전해질이 받은 전단은 판 없이 0.03–0.07 (뚜껑이 칸의 어디에 있느냐에 따라), 끼우면 어디서나 0.083–0.087 이었다 (민 것 0.080 · `docs/reviews/mpm3d_base_repro_20261230/plates.txt`).  엔진을 고치지 않아도 된다.  활물질 반구를 박은 판 (agy 의 권고) 과 판 없는 주기 전단 (Codex 의 권고) 은 견줄 때만 쓴다.
3. **전단의 세기는 속도비가 아니라 층이 받은 전단 변형과 응력비 (전단 ÷ 수직) 로 적는다.**  처음 밀도가 다르면 같은 속도비라도 받은 전단이 다르다 (`yoshitomi…` L50 의 식).
4. **재는 것**: 기공률 · 활물질의 하중 몫 · 전해질의 소성 변형 · 피복 · 두께 방향과 옆 방향의 이온전도도 비 · 층의 속도 단면 · **접촉의 방향 셋** (중심을 잇는 선 = 단단한 공의 논문과 견줌 · 넓이로 잰 접촉면의 법선 = X 선과 이온 길 · 힘으로 잰 법선 = 하중의 길 · 모두 쌍의 종류마다).  방향은 누른 채와 놓은 뒤를 따로, 판에 닿은 접촉은 넣은 것과 뺀 것을 따로 낸다.  전단의 표시는 1축에서 대칭 때문에 0 이어야 하는 x–z 성분과 x − y 차에서 읽는다.
5. **같은 압력에서 · 같은 기공률에서 둘 다 견준다.**  하나만 보면 결론이 반대로 읽힌다.
6. **압력은 두 줄로** (판의 힘 ÷ 넓이 · 침대 안의 평균 응력) 적고 1축에서 둘이 맞는 것부터 보인다.
7. 침대 셋 넘게 (되풀이 없는 차 1–16 % 는 읽을 수 없다 · `unnikrishnan…` L454).
8. **믹싱 논문과 잇는 시험**: 전해질 덩어리 하나를 섞인 침대에 놓고 1축 ↔ 전단 뒤 1축으로 눌러, 덩어리가 풀리는지 본다.  풀리지 않으면 뭉침은 믹싱에서 다뤄야 한다는 말이 선다.

**도구에 더할 것** — `scripts/suyoung_3d_shear_dev.py` 는 목표 압력에 닿은 뒤에만 밀고 그대로 유지로 간다.  고칠 것 (시험 먼저 · 두 창의 지적): 밀고 나서 다시 누르기 · 받은 전단을 끝 높이가 아니라 ∫ds/h 로 적기 (높이가 20 % 줄면 12 % 크게 적는다) · 다 민 것을 상태에 남기기 · 마찰이 0 인 판을 '미끄러짐 1' 로 적지 않기 · 미는 동안 위아래 감쇠까지 꺼지지 않게 · 얇은 활물질 판.

## 근거 논문
논문 가지 판 `5b72a9f59` · 읽은 카드 = 위의 열다섯 편 (전단 · 롤 아홉 · 무른 입자의 방향 셋 · 등방과 옆 경계 둘 · 내부 마찰각 하나)

| 우리가 고른 것 | 값 | 문헌 (값 · 조건 · 논문) | 판정 · 할 일 |
|---|---|---|---|
| 전단을 거는 법 | 주기 상자 · 위판을 아래와 옆으로 | 같은 짜임 (`yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L50) · 롤을 그리지 말고 전단을 조절 변수로 (`unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode` L450) | 맞음 |
| 전단을 거는 압력과 차례 | 약 100 MPa 에서 민 뒤 300 MPa | 건식 롤의 선하중 230 N/mm (`gyulai2023_dry_electrode_calender_powder_premixing_homogeneity` L191) ÷ 닿는 길이 1.6–2.7 mm (`sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` L199) = 85–150 MPa (위쪽 어림 · 분말을 무는 두 롤이면 23–73) | 범위 안 |
| 전단의 양 | 1 과 0.1 | 속도비 5 가 1.5 → 1.8 g/cm³ 에서 0.91 (`yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L50) · 실제 롤은 위 표의 어림 | 범위 안 |
| 판과 입자의 마찰 | 두 값으로 | 두 논문 모두 적지 않음 (`yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L52) · 건식 롤 논문도 벽 마찰은 재지 않음 | 근거 없음 — 두 값으로 감도를 본다 |
| 전단을 읽는 성분 | x–z 성분 · x − y 차 | 서랍에 전단한 침대의 x–z 성분을 낸 논문이 없음 (찾은 낱말: off-diagonal · 주축 · 비대각) | 근거 없음 — 작은 침대의 1축에서 0 인지 먼저 본다 |

**우리가 이미 본 것** — 찾았지만 없음 — 찾은 낱말: 전단 · shear · 판 마찰.  지금까지의 침대는 모두 판이 미끄러운 1축이다.
**어긋나는 논문** — 전단이나 롤을 더해도 같은 기공률에서 구조가 거의 같다: `yoshitomi2026_dem_compression_shear_bimodal_se_agglomerate_disintegration` L51 · `unnikrishnan2026_dem_flat_plate_vs_roller_calendering_nmc622_electrode` L48.  접촉이 눕는 것은 롤만의 일이 아니다: `du2025_dem_fem_force_chain_collector_damage_calendering` L218 · `ge2022_xct_initial_structure_dem_calendering_nmc333` L161 · `song2025_insitu_ct_dem_cathode_calendering_nominal_stress_breakage` L227.  반대로 무른 황화물에서는 1축만으로 접촉면이 누르는 쪽으로 선다: `sakka2022_operando_xct_pressure_porosity_tortuosity_anisotropy_ncm111_lgps` L27.
**미리 본 답** — 300 MPa 의 기공률 차는 1 %p 아래 (소성 원판도 조밀해지면 차가 작다).  접촉의 방향은 ② 에서 x–z 성분이 1축의 흔들림 밖으로 나오고, ④ 는 흔들림 안일 수 있다.  피복은 ② 에서 는다 — 건식 전극 67 % ↔ 펠릿 31 % 라는 실험이 있지만 바인더와 용매가 함께 달라 크기는 옮기지 않는다 (`lee2024_shear_force_dry_process_cathode_coverage` L26).  기공률이 2 %p 넘게 갈리면 전단이 아니라 판 근처의 미끄러짐부터 의심한다.
