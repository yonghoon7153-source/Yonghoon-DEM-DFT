# SEI 연속체 모형 · 매개변수

SIB · 소듐 이온전지 · 장 `sib-model` · 논문 10편 · 읽기 카드 10편

> SEI가 자라는 연속체 모형의 반응식, 소듐 셀 모델의 매개변수와 전해질 수송 물성.

## 장 서문 — SEI 성장 식은 리튬 셀에서 왔고 소듐 셀 모형에는 SEI 항이 없다

*읽기 카드 10편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-31*

SEI(고체 전해질 계면막)는 전해질이 환원되어 음극 겉에 쌓이는 막이고, 리튬 셀에서는 이 막이 자라면서 리튬을 가져가 용량이 준다. [근거: Ekström · Lindbergh 2015 (`ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp`); Attia et al. 2019 (`attia2019_carbon_black_sei_growth_model_experiment_part1`)]

막이 자라는 속도를 셈한 모형 다섯 편은 모두 리튬 셀의 것인데, 무엇이 성장을 붙잡는지에서 답이 갈리고 넣은 값도 대부분 맞추거나 고른 것이다. [근거: Ekström · Lindbergh 2015 (`ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp`); Röder et al. 2017 (`roeder2017_multiscale_sei_film_growth_kmc_continuum`); Das et al. 2019 (`das2019_carbon_black_sei_growth_model_kinetics_part2`); von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`); Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`)]

소듐 쪽에는 잰 전해질 물성과 하드카본 셀 하나의 모형이 있지만, 그 모형에는 SEI의 항이 없다. [근거: Landesfeind et al. 2021 (`landesfeind2021_lipf6_napf6_transport_properties_electrolyte`); Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part1_parameters`); Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part2_validation`)]

### 무엇이 성장을 붙잡나

막이 자라는 빠르기는 가장 느린 단계가 정하는데, 리튬 셀의 모형 다섯 편은 무엇이 막을 지나느냐에서부터 갈린다. Ekström · Lindbergh 2015와 Weng et al. 2023은 용매가 막을 지나 전극 면까지 와서 환원된다고 두었고, Röder et al. 2017과 Das et al. 2019는 전자가 막을 건넌다고 두었다. von Kolzenberg et al. 2020은 막 속의 중성 리튬 원자(Li⁰)가 전자를 나른다고 보았고, 막이 두꺼워지면서 전극 면의 반응, 확산, 전기 이동(전기장에 밀리는 흐름)이 차례로 성장을 붙잡는다고 풀었다. 이 모형에서 두께는 시간에 비례해 늘다가 시간의 제곱근을 따르고, 마지막 구간에서는 충전 때 다시 시간에 비례하고 방전 때 멈춘다. 이 마지막 구간을 실험과 맞댄 그림은 없다. [근거: Ekström · Lindbergh 2015 (`ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp`); Röder et al. 2017 (`roeder2017_multiscale_sei_film_growth_kmc_continuum`); Das et al. 2019 (`das2019_carbon_black_sei_growth_model_kinetics_part2`); von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`); Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`)]

시간의 제곱근을 따른다는 사실만으로는 어느 기전인지 가릴 수 없다. von Kolzenberg et al. 2020은 셀을 세워 두는 저장 때 보이는 이 법칙이 용매 확산, 전자 전도, 터널링, 중성 리튬 확산에서 모두 나온다고 적었다. 저장 손실이 충전 상태(SOC)에 따라 다르다는 관찰을 두고도 Ekström · Lindbergh 2015는 용매 확산에 반응을 더했고, von Kolzenberg et al. 2020의 저자들은 앞선 논문에서 중성 리튬 확산을 골랐다. 확산이 느린 단계가 되면 Ekström · Lindbergh 2015의 식에서는 SOC, 곧 흑연 전위에 따른 차이가 줄어들지만, von Kolzenberg et al. 2020의 식에서는 전위 의존이 더 세진다. 검토 측이 이 식을 셈하면 전위가 0.1 V 낮아질 때 성장은 반응 구간에서 2.3배, 확산 구간에서 46배 빨라진다. [근거: Ekström · Lindbergh 2015 (`ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp`); von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`)]

### 왜 넣을 때 더 자라나

리튬 셀의 카본블랙에서 SEI로 간 전하는 리튬을 뺄 때보다 넣을 때 훨씬 많다. Attia et al. 2019는 둘째 사이클의 dQ/dV(전압이 1 V 바뀌는 동안 흐른 전하)에서 용량이 더 변하지 않는 뒤쪽 사이클의 것을 빼서 이 전하를 얻었다. 넣을 때 시간당 속도는 전류를 따라 직선으로 늘지만(기울기 0.11 ± 0.01), 한 사이클에 잃는 전하는 전류가 클수록 적다. 정전류에서는 SEI가 전류를 나눠 가져 넣는 시간이 길어지는데, 전위를 0.1 V에 붙잡아 이 효과를 없애도 넣는 쪽이 더 컸다. 다만 검토 측이 그림에서 읽어 셈하면 이때 빼는 쪽 전하도 넣는 쪽의 26–33 %여서, 뺄 때 자라지 않는다고 말할 수는 없다. [근거: Attia et al. 2019 (`attia2019_carbon_black_sei_growth_model_experiment_part1`)]

까닭을 설명하는 방식은 세 가지다. 흑연 셀을 푼 Ekström · Lindbergh 2015와 Weng et al. 2023은 리튬을 넣는 충전 때 흑연이 부풀어 막이 갈라진다고 두었지만, Attia et al. 2019는 카본블랙에서 막이 깨진다는 가설의 가능성이 낮다고 적었다. Das et al. 2019는 막의 전자 전도도가 막 속 Li⁺ 농도의 제곱을 따른다고 두어 카본블랙 실험의 비대칭을 매개변수 한 벌로 그려 냈지만, 값을 맞춘 실험과 견준 실험이 같다. von Kolzenberg et al. 2020은 같은 실험을 삽입 과전위(리튬이 드나들 때 전극 전위가 평형에서 벗어난 크기)로 설명했지만, 뺄 때의 성장은 0으로 나와 실험과 어긋났다. 이 과전위는 검토 측의 셈으로 0.24–0.34 V여서, C/5까지의 삽입을 준평형(거의 평형)으로 본 Attia et al. 2019와도 맞지 않는다. [근거: Ekström · Lindbergh 2015 (`ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp`); Attia et al. 2019 (`attia2019_carbon_black_sei_growth_model_experiment_part1`); Das et al. 2019 (`das2019_carbon_black_sei_growth_model_kinetics_part2`); von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`); Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`)]

### 환원 전위가 갈리는 까닭

측정 곡선에서 신호가 보이는 전위를 곧바로 환원 전위로 읽을 수는 없다. Weng et al. 2023은 리튬 셀 모형에 EC(에틸렌 카보네이트)의 반응 전위로 문헌의 0.8 V(Li/Li⁺ 기준)를 넣었는데, EC의 dQ/dV 봉우리는 음극 전위 0.4 V 아래에 섰다. 원문은 이 봉우리를 느린 단계가 반응에서 확산으로 넘어가는 자리로 풀이하고, 문헌의 환원 전위가 제각각인 까닭도 이것으로 일부 설명된다고 적었다. Attia et al. 2019의 둘째 사이클에서 SEI 전하가 보이기 시작하는 ∼0.3 V(Li⁺/Li 기준)도, 검토 측은 환원 전위가 아니라 이미 막이 덮인 전극에서 더 자라는 전하가 눈에 띄는 자리로 본다. 우리가 계산할 전해질의 환원 전위는 이 값이 아니라, 같은 리튬 셀의 첫 사이클에만 나타나는 ∼0.9 V(vs Li) 평탄부와 견준다. [근거: Attia et al. 2019 (`attia2019_carbon_black_sei_growth_model_experiment_part1`); Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`)]

어느 성분이 먼저 막을 만드는지도 환원 전위의 차례만으로는 정해지지 않는다. Yao et al. 2023의 리튬 셀에서 염 LiFSI의 음이온 FSI⁻는 홀로 있으면 1.37–1.10 V(Li/Li⁺ 기준)에서 깨져 무기 막이 된다. 그러나 더 낮은 전위에서 환원되는 EC가 0.2 M 섞이면 FSI⁻는 먼저 막을 만들지 못하며, 그 까닭은 정해지지 않았다. Weng et al. 2023의 모형에서 첨가제 VC(바이닐렌 카보네이트)가 EC보다 먼저 봉우리를 내는 차례도, 검토 측은 모형의 결과가 아니라 넣은 전위에서 나온 것으로 본다. 우리 계산에서도 전위의 차례로 먼저 환원된다는 데까지만 말하고, 그것이 막을 만든다는 말로 넘어가지 않는다. [근거: Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`); Yao et al. 2023 (`yao2023_sei_nucleation_growth_model_li_ion`)]

### 맞춘 값을 옮길 수 있나

리튬 셀의 성장 식에 든 값은 대부분 잰 것이 아니라 맞추거나 고른 것이라, 검토 측은 물성으로 옮길 수 없다고 본다. 환원 반응의 전위만 보아도 Weng et al. 2023은 문헌에서 옮겼고, Das et al. 2019는 실험에 맞추었고, Ekström · Lindbergh 2015는 임의로 정했다. 검토 측이 25 °C로 셈하면 이 전위를 0.1 V 옮기는 일은 Ekström · Lindbergh 2015에서 반응 상수를 14.7배, Weng et al. 2023에서 속도 상수를 49배 바꾸는 일과 맞먹어 둘을 따로 정할 수 없다. Röder et al. 2017의 막 두께도 전자가 막을 건널 때 드는 장벽을 알맞은 두께가 나오도록 고른 결과다. 이 장의 카드 가운데 맞춤에 쓰지 않은 자료로 시험했다고 적힌 모형은 Ekström · Lindbergh 2015 하나이며, 낮은 온도에서는 맞았지만 45 °C에서는 손실이 실험보다 작게 나왔다. [근거: Ekström · Lindbergh 2015 (`ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp`); Röder et al. 2017 (`roeder2017_multiscale_sei_film_growth_kmc_continuum`); Das et al. 2019 (`das2019_carbon_black_sei_growth_model_kinetics_part2`); von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`); Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part2_validation`); Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`)]

계산으로 얻은 환원 전위나 장벽도 낱개로는 이 식들에 넣을 수 없다. Röder et al. 2017은 확산과 전하 수지를 푸는 연속체 모형에 kMC(사건을 확률로 하나씩 일으키는 동역학 몬테카를로)를 이어 막을 쌓았고, 아홉 반응 가운데 셋의 장벽을 앞선 DFT(밀도 범함수 이론) 문헌에서 가져왔다. 이런 장벽 칸에 우리가 계산할 값을 넘길 때는 장벽 하나가 아니라 앞 계수, 전하 이동 계수, 출발 상태, 전위의 0까지 한 벌로 넘겨야 한다. 우리가 셈할 첫 전자의 환원 전위는 알짜 반응의 평형 전위가 아니고 기준도 소듐이라, Ekström · Lindbergh 2015의 평형 전위 자리에 그대로 들어가지 않는다. von Kolzenberg et al. 2020은 막 바깥 면의 환원이 곧바로 끝난다고 두어 환원 전위나 고리 열림 장벽이 들어갈 자리가 없다. [근거: Ekström · Lindbergh 2015 (`ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp`); Röder et al. 2017 (`roeder2017_multiscale_sei_film_growth_kmc_continuum`); von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`)]

### 소듐 값은 어디까지 있나

소듐 전해질의 수송 물성은 리튬 전해질과 나란히 잰 자료가 있다. Landesfeind et al. 2021은 소듐염 NaPF₆와 리튬염 LiPF₆를 EC와 DEC(다이에틸 카보네이트)를 섞은 같은 용매에 녹여 쟀고, 전도도는 1 M까지 비슷하다가 그 위에서 소듐 쪽이 높았다. 전류 가운데 양이온이 나르는 몫인 운반율도 잰 농도 모두에서 소듐 쪽이 컸지만, 검토 측은 두 염을 잰 셀의 첨가제와 전류, 금속 전극이 달라 방향까지만 믿는다. 원문은 소듐의 운반율이 농도를 따라 줄어 2 M에서 ≈0.3이 된다고 적었다. Chayambuka et al. 2022의 소듐 셀 모형은 EC와 PC(프로필렌 카보네이트)를 섞은 NaPF₆ 전해질에 농도와 상관없는 상수 0.45를 넣었다. [근거: Landesfeind et al. 2021 (`landesfeind2021_lipf6_napf6_transport_properties_electrolyte`); Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part2_validation`)]

소듐 셀의 모형은 전극의 두께 방향과 입자의 반지름 방향을 함께 푸는 P2D(유사 이차원) 모형이고, 대상은 하드카본 음극과 NVPF(Na₃V₂(PO₄)₂F₃) 양극의 셀 하나다. Chayambuka et al. 2022의 1부는 전극 두께와 입자 반지름을 쟀고, 입자 속 확산 계수와 속도 상수는 전압 곡선에 모형을 맞추어 얻었다. 2부는 이 값을 출발점으로만 쓰고 방전 곡선에 다시 맞추어, 네 방전율의 셀 전압을 평균 오차 1.47 % 안에서 그렸다. 검토 측은 다시 맞춘 고체의 확산 계수와 속도 상수가 앞서 얻은 값의 2–6 배라고 읽었고, 이 일치를 예측이 아니라 맞춤으로 본다. SEI를 만드는 부반응과 막의 저항은 이 식에 없다. [근거: Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part1_parameters`); Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part2_validation`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 전류를 따라 느는 SEI 속도 기울기(리튬 카본블랙) | 0.11 ± 0.01 | Attia et al. 2019 (`attia2019_carbon_black_sei_growth_model_experiment_part1`) |
| EC의 반응 전위(Li/Li⁺ 기준, 문헌 입력) | 0.8 V | Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`) |
| SEI 환원을 묶은 평형 전위(리튬, 맞춤) | 0.73 V vs Li/Li⁺ | Das et al. 2019 (`das2019_carbon_black_sei_growth_model_kinetics_part2`) |
| Li⁺ 곁 EC 고리 열림 장벽(문헌 DFT) | 42.68 kJ/mol | Röder et al. 2017 (`roeder2017_multiscale_sei_film_growth_kmc_continuum`) |
| NaPF₆ 전도도(1 M, EC:DEC, 25 °C) | 8.85 mS/cm | Landesfeind et al. 2021 (`landesfeind2021_lipf6_napf6_transport_properties_electrolyte`) |
| LiPF₆ 전도도(1 M, EC:DEC, 25 °C) | 8.44 mS/cm | Landesfeind et al. 2021 (`landesfeind2021_lipf6_napf6_transport_properties_electrolyte`) |
| 소듐 하드카본의 고체 확산 계수(맞춤) | 3.6 × 10⁻¹⁶ m²/s | Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part1_parameters`) |
| 소듐 셀 전압의 가장 큰 평균 오차(맞춤) | 1.47 % | Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part2_validation`) |

### 아직 열린 문제

- 소듐 셀에서 SEI가 자라는 속도를 푼 식은 이 장의 카드 가운데 없다. 리튬 쪽에서도 Ekström · Lindbergh 2015, von Kolzenberg et al. 2020, Weng et al. 2023의 식에는 막이 녹아 나가는 항이 없다. Chayambuka et al. 2022의 소듐 셀 모형에 SEI를 넣으려면 부반응과 녹는 항부터 새로 넣어야 한다. [근거: Ekström · Lindbergh 2015 (`ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp`); von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`); Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part1_parameters`); Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part2_validation`); Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`)]
- 리튬을 넣을 때 SEI가 더 자라는 까닭은 정해지지 않았다. 같은 카본블랙 실험을 두고 Das et al. 2019는 전자가 막을 건너는 단계가 느리다고 가정했고, von Kolzenberg et al. 2020은 0.05 C보다 느린 전류가 아니면 둘째 사이클의 성장을 반응이 붙잡는다고 결론지었다. 막의 전자 전도도나 막 속 Li⁺ 농도를 직접 잰 자료는 이 장의 카드 가운데 없다. [근거: Attia et al. 2019 (`attia2019_carbon_black_sei_growth_model_experiment_part1`); Das et al. 2019 (`das2019_carbon_black_sei_growth_model_kinetics_part2`); von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`)]
- 막이 처음 전극을 덮는 과정을 성장 식에 넣을 숫자는 이 장의 카드 가운데 없다. 막을 고르게 둔 연속체 모형은 옆 방향의 무늬를 보지 못하고, Röder et al. 2017의 섬 무늬는 가정한 결합 에너지에서 나온다. Yao et al. 2023은 리튬 셀에서 막의 씨앗인 핵이 생겨 자라는 모양을 갈랐지만 핵 생성 속도의 값은 내지 않았다. [근거: Röder et al. 2017 (`roeder2017_multiscale_sei_film_growth_kmc_continuum`); Yao et al. 2023 (`yao2023_sei_nucleation_growth_model_li_ion`)]
- 빠른 방전에서 소듐 셀을 붙잡는 것이 무엇인지도 열려 있다. Chayambuka et al. 2022의 1부는 NVPF의 낮은 확산 계수와 큰 옴 강하를 들었고, 2부는 양극 집전체 쪽의 전해질이 바닥난다는 결과를 더했다. 검토 측은 이 고갈이 맞춘 전해질 확산 계수에 걸려 있다고 본다. 이 값을 바꾼 검토 측의 셈에서는 고갈 없이도 방전 용량이 그대로였지만, 그 셈은 원문의 고갈을 되살리지 못했다. [근거: Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part1_parameters`); Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part2_validation`)]

### 먼저 읽을 논문

1. Attia et al. 2019 (`attia2019_carbon_black_sei_growth_model_experiment_part1`) — 여러 모형이 함께 설명하려 한 리튬 셀의 카본블랙 실험이라, 무엇을 재고 무엇을 가정했는지부터 알 수 있다.
2. von Kolzenberg et al. 2020 (`vonkolzenberg2020_sei_growth_regimes_continuum_model`) — 느린 단계마다 시간, 전위, 전류 의존이 다르다는 틀이 있어 다른 성장 모형을 견주는 기준이 된다.
3. Weng et al. 2023 (`weng2023_formation_sei_growth_model_multi_reaction`) — 넣은 반응 전위와 dQ/dV 봉우리가 서는 전위가 왜 다른지를 리튬 셀 하나의 첫 충방전으로 보여 준다.
4. Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part1_parameters`) — 소듐 셀의 입력값마다 잰 것인지 맞춘 것인지가 가려져 있어 2부의 맞춤을 읽는 바탕이 된다.
5. Chayambuka et al. 2022 (`chayambuka2022_sib_physics_based_model_part2_validation`) — 소듐 셀 모형이 무엇을 풀고 무엇을 뺐는지 드러나, SEI를 더할 때 비어 있는 자리를 볼 수 있다.

## 이 장의 논문 (10편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `ekstrom2015_sei_capacity_fade_growth_model_graphite_lfp` | Ekström · Lindbergh 2015 | A Model for Predicting Capacity Fade due to SEI Formation in a Commercial Graphite/LiFePO₄Cell | 용매 환원 반응과 막 속 확산을 이은 식 하나로 리튬 흑연 셀의 저장과 순환 손실이 맞고, 맞춤에 쓰지 않은 순환은 25 °C에서만 잘 맞는다. |
| `roeder2017_multiscale_sei_film_growth_kmc_continuum` | Röder et al. 2017 | Multi-Scale Simulation of Heterogeneous Surface Film Growth Mechanisms in Lithium-Ion Batteries | 리튬 셀의 흑연 입자 모형에 SEI 막의 kMC를 이어 풀면, 입자 크기는 막이 자라는 빠르기를 바꾸고 0 V의 끝 두께는 거의 바꾸지 않는다. |
| `attia2019_carbon_black_sei_growth_model_experiment_part1` | Attia et al. 2019 | Electrochemical Kinetics of SEI Growth on Carbon Black: Part I. Experiments | 리튬 셀의 둘째 사이클에서 카본블랙의 SEI로 간 전하는 리튬을 뺄 때보다 넣을 때 훨씬 많고, 그 평균 속도는 전류와 함께 는다. |
| `das2019_carbon_black_sei_growth_model_kinetics_part2` | Das et al. 2019 | Electrochemical Kinetics of SEI Growth on Carbon Black: Part II. Modeling | 리튬 셀의 카본 블랙에서 SEI의 전자 전도도를 막 속 Li⁺ 농도의 제곱으로 둔 모형이 C/100–C/5의 성장 비대칭을 매개변수 한 벌로 그려 냈다. |
| `vonkolzenberg2020_sei_growth_regimes_continuum_model` | von Kolzenberg et al. 2020 | Solid–Electrolyte Interphase During Battery Cycling: Theory of Growth Regimes | 중성 리튬이 전자를 나른다고 보면, 리튬 SEI는 두꺼워지면서 반응, 확산, 전기 이동이 차례로 성장을 붙잡는다. |
| `landesfeind2021_lipf6_napf6_transport_properties_electrolyte` | Landesfeind et al. 2021 | Comparison of Ionic Transport Properties of Non-Aqueous Lithium and Sodium Hexafluorophosphate Electrolytes | 같은 카보네이트 용매에서 NaPF₆의 전도도는 1 M까지 LiPF₆와 비슷하고 그 위에서 더 높으며, 양이온 운반율은 잰 농도 모두에서 더 크다. |
| `chayambuka2022_sib_physics_based_model_part1_parameters` | Chayambuka et al. 2022 | Physics-based modeling of sodium-ion batteries part I: Experimental parameter determination | 모형에 넣을 전극 값을 한 벌로 모았고, 이 소듐 온 셀의 용량은 느린 방전에서 하드카본이, 빠른 방전에서 NVPF가 정했다. |
| `chayambuka2022_sib_physics_based_model_part2_validation` | Chayambuka et al. 2022 | Physics-based modeling of sodium-ion batteries part II. Model and validation | 하드카본 음극을 쓴 소듐 셀 모형은 확산 계수와 속도 상수를 다시 맞춘 뒤 네 방전율의 셀 전압을 평균 오차 1.47 % 안에서 그렸다. |
| `weng2023_formation_sei_growth_model_multi_reaction` | Weng et al. 2023 | Modeling Battery Formation: Boosted SEI Growth, Multi-Species Reactions, and Irreversible Expansion | EC와 VC의 환원을 넣은 리튬 셀 모형에서 dQ/dV 봉우리는 넣은 반응 전위보다 낮게 서고, 원문은 이를 반응 한계에서 확산 한계로 넘어가는 자리로 풀이한다. |
| `yao2023_sei_nucleation_growth_model_li_ion` | Yao et al. 2023 | Nucleation and Growth Mode of Solid Electrolyte Interphase in Li-Ion Batteries | 리튬 셀에서 LiFSI가 만든 SEI는 전위를 낮출수록 한꺼번에 생겨 옆으로 자라는 모양에 다가가고, EC를 더한 전해질의 SEI는 늘 그 모양에 가장 가깝다. |
