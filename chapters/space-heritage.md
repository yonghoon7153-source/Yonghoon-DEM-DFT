# 우주 배터리 실적 · 표준

우주배터리 · 장 `space-heritage` · 논문 9편 · 읽기 카드 9편

> NASA · JAXA · ESA · SpaceX가 우주에서 쓴 배터리와 그 인증 · 안전 규격.

## 장 서문 — 비행 실적은 온도를 관리한 전지에서 나왔다

*읽기 카드 9편을 엮어 쓴 글 · 항목 29개 중 29개 검증 통과 · 2026-12-01*

국제우주정거장과 화성에서 쌓인 전지 실적은 모두 히터, 냉각 루프, 예열로 셀 온도를 관리한 조건에서 나왔다. [근거: Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`); Penni J. Dalton 2021 (`dalton2021_iss_liion`); West et al. 2021 (`perseverance_ingenuity_battery`); Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`)]

전고체전지의 비행 근거는 히터로 셀 온도를 맞춘 국제우주정거장 시험 한 건이다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`); Yost · Kempa · Burkhard 외 2026 (`yost2026_nasa_smallsat_soa_power`)]

전고체전지가 극저온 노출을 견딘다는 결과와 >500 Wh/kg 같은 높은 specific energy는 아직 지상 시험과 개발 보고에 머문다. [근거: NASA Technology Transfer, LEW-TOPS-167 … (`nasa_sabers_patents`); Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`); Joe Atkinson 2026 (`nasa_spears_2026`)]

### 정거장의 리튬이온

국제우주정거장의 리튬이온 배터리는 기존 장비를 그대로 쓰는 조건에서 들어갔고, 초기 궤도 용량은 예측을 조금 웃돌았다. 니켈·수소 배터리 두 대의 자리는 리튬이온 배터리 한 대와 어댑터 판 한 장이 채웠다. Bowens et al. 2017에 따르면 운용 중 충전 끝 전압은 셀당 3.95 V였다. 정거장 부하로 잰 초기 평균 용량은 두 채널에서 110.2 Ah와 112.0 Ah였다. 배터리 ORU의 정격 용량은 셀당 더 높은 전압까지 충전한 값이어서 궤도에서 잰 용량과 충전 조건이 다르다. [근거: Bowens, Dalton, North & Balcer 2017 (`bowens2017_iss_liion_startup_cycling`); Penni J. Dalton 2021 (`dalton2021_iss_liion`)]

궤도에서 쌓은 사이클 수는 아직 수명 목표에 못 미치고, 더 긴 기록은 지상 시험에서 나왔다. Dalton 2021이 보고한 궤도 누적 실적은 약 16,000 사이클이고, 설계 목표는 60,000 사이클이다. 원문이 지상 수명 시험의 방전 깊이와 온도를 밝히지 않아 누적 횟수만으로는 궤도와 지상의 열화를 견줄 수 없다. Bowens et al. 2017이 지상 셀 시험에서 적은 용량 손실 2.3 %/yr에는 기준 용량과 계산법이 없고, 검토 측은 첫 로트의 초기 평균 용량을 기준으로 ≈1.9 %/yr를 다시 계산했다. 이 지상 기록을 우리 전고체전지의 저궤도 수명 시험과 견주려면 방전 깊이, 셀 온도, 충전 끝 전압이 맞는지부터 확인해야 한다. [근거: Bowens, Dalton, North & Balcer 2017 (`bowens2017_iss_liion_startup_cycling`); Penni J. Dalton 2021 (`dalton2021_iss_liion`)]

### 고장 대비와 규격

국제우주정거장 배터리는 과충전·과방전·과열을 고장이 둘 겹쳐도 막고, 이 요건을 충족할 수 없는 셀 내부 단락은 걸러 내고 가두는 방식으로 대비했다. Dalton 2021에 따르면 배터리 함의 하드웨어는 셀 전압이 4.5 V까지 오르거나 2.00 V까지 내려가거나 셀 온도가 190 °F에 이르면 그 셀을 회로에서 영구 격리한다. 결함 셀이 조립될 가능성은 원자재 검사와 모든 셀의 인수 시험, 엑스선 검사로 낮췄다. 실제 셀 여섯 개와 모의 셀 스물네 개를 넣은 비행형 시험에서 열폭주는 이웃 셀로 번지지 않았고 불꽃도 함 밖으로 나오지 않았다. 검토 측은 이 구성이 모든 셀이 실제로 에너지를 방출할 수 있는 조건과 다르다며 결론을 시험 구성에 한정한다. [근거: Penni J. Dalton 2021 (`dalton2021_iss_liion`)]

유인 우주비행용 전지 규격은 전지를 다루는 사람과 전지가 놓이는 공간을 함께 안전의 대상으로 삼는다. 존슨 우주센터의 JSC-20793 Rev D 범위문은 지상 인력과 승무원이 전지를 안전하게 취급하고, 밀폐된 선내와 거주 구역에 인접한 비가압 공간에서도 안전하게 쓸 수 있어야 한다고 명시한다. 검토 측은 이 등록 기록이 규격의 존재와 용도는 뒷받침하지만 개별 시험 조건과 합격 기준은 제시하지 않는다고 본다. 검토 측은 기획 자료에 적힌 80 Wh 초과 조건이 어느 전지에 적용되는지도 규격 전문이 있어야 확인할 수 있다고 본다. 우리의 Li₆PS₅Cl과 Li₅.₄PS₄.₄Cl₁.₆ 분해 개시 전압 계산만으로는 전지가 열폭주 전파 시험에 합격할지 판단할 수 없다. [근거: NASA Johnson Space Center, JSC-20793 Rev D 2017 (`nasa_jsc20793_revD`)]

### 온도 관리와 저온 수치

화성과 궤도에서 쌓인 실적의 공통 조건은 셀 온도 관리였다. 제트추진연구소 평가팀(2017)에 따르면 화성 탐사 로버(MER)는 방사성동위원소 히터와 열스위치로 배터리 온도를 관리했고, 이 배터리는 평가 당시 13년 넘게 화성 표면에서 전력을 공급했다. West et al. 2021에서 퍼서비어런스 로버는 예열용·생존용 히터를 가동했고, 인제뉴어티 헬리콥터는 비행 전에 배터리를 약 20 °C로 예열했다. 궤도에서도 국제우주정거장의 리튬이온 배터리는 셀 히터와 암모니아 냉각 루프로, 황화물 전고체 팩은 히터로 셀 온도를 조절했다. 검토 측은 화성 비행의 성공을 화성 외기 온도에서 방전할 수 있다는 근거로 보지 않는다. [근거: Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`); West et al. 2021 (`perseverance_ingenuity_battery`); Penni J. Dalton 2021 (`dalton2021_iss_liion`); Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`)]

저온 수치는 같은 온도라도 시험 결과, 요구값, 전하량의 비처럼 서로 다른 양을 가리킨다. 제트추진연구소 평가팀(2017)은 액체 전해질을 개선한 셀을 −40 °C에서 천천히 방전해 약 150 Wh/kg을 얻었다고 보고했다. 검토 측은 이 저온 방전과 충전이 별개 시연이고 정확한 방전율과 충전 프로파일이 제시되지 않았다고 지적했다. Dalton 2021의 −40 ~ +60 °C는 발사부터 활성화까지의 비작동 온도 요구이지 저온 충방전 시험의 결과가 아니다. 검토 측은 저온에서 꺼낸 전하량이나 방전용량의 비도 에너지 유지율이나 소재 고유의 저온 용량 유지율로 쓰지 않는다. [근거: Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`); Penni J. Dalton 2021 (`dalton2021_iss_liion`); West et al. 2021 (`perseverance_ingenuity_battery`)]

### 전고체의 궤도 실증

전고체전지의 궤도 근거는 국제우주정거장 노출부에서 히터로 온도를 조절한 황화물 전고체 팩 하나다. Miyazawa et al. 2025는 셀 열다섯 개를 병렬로 묶은 팩을 434일 동안 562 사이클 운용했다. 원문은 궤도 팩의 용량 감소가 약 2 %로 지상 대조의 약 3 %와 비슷해 지상 시험으로 궤도 수명을 추정할 수 있다고 보았다. Yost et al. 2026이 전고체전지의 비행 근거로 인용한 것도 일본 우주항공연구개발기구의 이 국제우주정거장 시험 한 건이다. 이 보고서는 시험 기간만 적고 셀 온도나 용량 유지율은 제시하지 않는다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`); Yost · Kempa · Burkhard 외 2026 (`yost2026_nasa_smallsat_soa_power`)]

검토 측은 궤도에서 큰 용량 저하가 없었다는 결론과 지상과 궤도의 감소율이 같다는 주장을 구분한다. 궤도 팩의 첫 측정값은 원문이 기준으로 삼은 62회 값보다 낮았고, 첫 측정값에 견주면 마지막 용량은 오히려 컸다. 궤도 팩의 기본 특성 시험에서 20 °C와 23 °C 사이의 용량 차이는 ≈ 2.4 %였다. 궤도에서 시험한 팩은 하나였고 오차막대도 없었다. 검토 측은 온도에 따른 차이가 열화 신호와 비슷한 만큼 온도 보정 없이 감소율의 정량적 일치를 말하기 어렵다고 본다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`)]

### 전고체 강점의 근거

전고체전지의 극저온 결과는 추위 속에서 작동한 시험과 노출했다가 되돌린 시험에서 따로 나왔다. Miyazawa et al. 2025의 셀은 −40 °C에서 방전한 용량이 25 °C 용량의 30 %를 넘었다. 극저온에 보관한 셀은 상온으로 되돌린 뒤 방전했을 때 용량 저하가 검출되지 않았다. Atkinson 2026이 전한 NASA의 소형 전고체 코인셀은 −80 °C에서 다소 낮은 성능으로 작동했지만, 더 낮은 극온에서는 노출 뒤 손상이 없었을 뿐 머무는 동안 작동하지 않았다. 검토 측은 이 기사에 부하와 용량이 없고 충전과 방전도 구분되지 않아 그 온도에서 충전할 수 있다고 결론지을 수 없다고 본다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`); Joe Atkinson 2026 (`nasa_spears_2026`)]

전고체전지의 높은 specific energy는 질량 산정 범위가 공개되지 않은 보고이거나 개발 전망이다. NASA의 고체전지 프로그램 SABERS의 개발팀은 전기항공용 고체 리튬–황 전지에서 >500 Wh/kg을 달성했다고 보고했다. 검토 측은 어느 시제품의 어느 부품까지 질량에 넣었는지 공개되지 않아 이 값을 포트폴리오 수준의 달성 보고로 본다. 별도 기술 소개서가 제시한 TRL 4는 파우치 밖에서 유체로 압력을 가하는 케이스의 등급이다. 제트추진연구소 평가팀(2017)이 제시한 무기 전고체의 250–350 Wh/kg도 박막에서 잰 값이 아니라 개발 성공을 전제로 한 전망이다. [근거: NASA Technology Transfer, LEW-TOPS-167 … (`nasa_sabers_patents`); Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| ISS 리튬이온 배터리의 궤도 누적 사이클 | 약 16,000 사이클 | Penni J. Dalton 2021 (`dalton2021_iss_liion`) |
| ISS 셀의 영구 격리 문턱(고전압·저전압·고온) | 4.5 V · 2.00 V · 190 °F | Penni J. Dalton 2021 (`dalton2021_iss_liion`) |
| 열관리한 MER 배터리의 화성 운용 기간 | 13년 초과 | Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`) |
| 황화물 전고체 궤도 팩의 노출 기간·사이클 | 434일 · 562 사이클 | Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`) |
| 히터를 쓴 궤도 팩의 연속 충방전 셀 온도 | 19–23 °C | Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`) |
| 120 °C 2100 h 보관 뒤 전고체 단셀 용량 | 81 % | Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`) |
| NASA 전고체 코인셀의 작동 보고 최저 온도 | −80 °C | Joe Atkinson 2026 (`nasa_spears_2026`) |
| SABERS 보고 질량당 에너지(범위 미공개) | >500 Wh/kg | NASA Technology Transfer, LEW-TOPS-167 … (`nasa_sabers_patents`) |

### 아직 열린 문제

- 달의 밤 동안 보온하지 않은 전고체전지를 다시 데워 쓰는 운용은 아직 검증되지 않았다. Atkinson 2026의 기사에는 달의 밤 내내 셀을 극저온에 둔 시험 기록이 없고, 제트추진연구소 평가팀(2017)의 보고서에도 가열 없이 방치한 Li₆PS₅Cl 전지의 재가열 뒤 회복 자료가 없다. Miyazawa et al. 2025의 달 낮·밤 모사 시험에서는 12 사이클 뒤 용량이 첫 회의 70 %를 넘는 수준까지 줄었고, 원문은 이를 상당한 열화로 평가했다. [근거: Joe Atkinson 2026 (`nasa_spears_2026`); Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`); Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`)]
- 전고체전지가 열관리와 가압 구조까지 포함한 시스템 질량을 줄이는지는 아직 계산할 수 없다. Dalton 2021에는 히터 전력과 냉각 루프의 질량 몫이 없고, Atkinson 2026에는 예열에 드는 에너지와 시간이 없다. 유체 가압 케이스를 다룬 NASA 기술 소개서도 실제 가압값과 용기·유체의 질량을 공개하지 않았다. 우리 전고체전지의 열관리 이득을 비교하려면 같은 부하와 수명을 전제로 예열 에너지와 히터·포장·가압 구조의 질량을 함께 계상해야 한다. [근거: Penni J. Dalton 2021 (`dalton2021_iss_liion`); Joe Atkinson 2026 (`nasa_spears_2026`); NASA Technology Transfer, LEW-TOPS-167 … (`nasa_sabers_patents`); West et al. 2021 (`perseverance_ingenuity_battery`)]
- 전고체 셀이 우주에서 거쳐야 할 전지 전용 시험의 조건은 이 자료들로 정해지지 않는다. JSC-20793 Rev D의 등록 기록에는 시험 조건과 합격 기준이 없고, 문서 상태가 ACTIVE여도 특정 사업이 이 규격을 요구조건으로 채택했는지는 별도 근거가 필요하다. Yost et al. 2026이 인용한 일반 환경 검증 표준도 배터리 전용 시험이 아니라 위성의 발사 진동을 다룬다. [근거: NASA Johnson Space Center, JSC-20793 Rev D 2017 (`nasa_jsc20793_revD`); Yost · Kempa · Burkhard 외 2026 (`yost2026_nasa_smallsat_soa_power`)]
- 우주 용도로 시험하거나 거론된 전고체 셀 세 종은 전해질 조성이 확인되지 않아 우리 계산과 바로 이어지지 않는다. Miyazawa et al. 2025는 Li₆PS₅X의 X를 밝히지 않았고, SPEARS와 SABERS 전해질의 조성도 알려지지 않았다. 그래서 우리 Li₆PS₅Cl 계산 물성을 이 셀들의 물성으로 대입하거나 이 셀들의 구동 결과로 우리 계산의 경향을 검증할 수 없다. [근거: Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`); Joe Atkinson 2026 (`nasa_spears_2026`); NASA Technology Transfer, LEW-TOPS-167 … (`nasa_sabers_patents`)]

### 먼저 읽을 논문

1. Yost · Kempa · Burkhard 외 2026 (`yost2026_nasa_smallsat_soa_power`) — 소형 우주선 전력계에서 리튬이온전지가 표준이고 전고체전지가 후보라는 현재 구도와 제품 수치의 한계를 먼저 잡아 준다.
2. Penni J. Dalton 2021 (`dalton2021_iss_liion`) — 국제우주정거장 리튬이온 배터리의 고장 대비, 온도 제어, 수명 목표와 궤도 실적을 한 발표에서 다뤄 다른 논문을 견줄 기준이 된다.
3. Miyazawa et al. 2025 (`miyazawa2025_iss_assb_demo`) — 궤도 운용 결과가 있는 유일한 황화물 전고체전지 자료로, 지상 시험과 궤도 결과의 차이를 직접 다룬다.
4. West et al. 2021 (`perseverance_ingenuity_battery`) — 임무에 따라 전지 시험 기준과 온도 관리가 어떻게 달라지는지를 화성 로버와 헬리콥터로 보여 준다.

## 이 장의 논문 (9편)

제 축의 장(주 장)은 그대로 두고 이 장에도 실은 논문이다. 우주 표지는 digest 의 `space:` 주석 그대로다.

| digest | 저자 · 연도 | 제목 | 주 장 | 우주 표지 | 한 줄 결론 |
|---|---|---|---|---|---|
| `nasa_jpl_d101146_energy_storage` |  | Energy Storage Technologies for Future Planetary Science Missions | 분야 지도와 리뷰 (`se-review`) | scenario=D,E · hyp= · claim= | 외행성 착륙선에는 순항 끝에 남은 에너지가, 화성 궤도선에는 반복 수명이, 헬리콥터에는 이륙할 때의 출력이 전지 선택 기준이 된다. |
| `nasa_sabers_patents` |  | NASA Technology Transfer, LEW-TOPS-167 · LEW-TOPS-187 | Li–S 전환형 양극 (`se-lis`) | scenario=A,D · hyp= · claim=V05 | 질량당 에너지 >500 Wh/kg은 전지 개발팀의 달성 보고이고, 기술성숙도 TRL 4는 별도로 공개한 가압 케이스의 등급이다. |
| `bowens2017_iss_liion_startup_cycling` | Bowens, Dalton, North & Balcer 2017 | International Space Station Lithium-Ion Battery Start-Up and Cycling | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=B · hyp= · claim=V03 | 국제우주정거장(ISS)의 첫 두 리튬이온 전력 채널은 셀당 충전 끝 전압을 3.95 V로 두고 ≈4,800회의 궤도 충방전을 거쳤다. |
| `nasa_jsc20793_revD` | NASA Johnson Space Center, JSC-20793 Rev D 2017 | Crewed Space Vehicle Battery Safety Requirements | 인접 분야와 기초 이론 (`se-adjacent`) | scenario= · hyp= · claim=V18 | JSC-20793 Rev D의 등록 기록은 전지 내부와 주변의 설계 조치뿐 아니라 전지를 안전하게 취급하고 사용할 수 있다는 입증도 규격의 목적으로 명시한다. |
| `dalton2021_iss_liion` | Penni J. Dalton 2021 | International Space Station Lithium-Ion Battery Safety Considerations | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=B · hyp=H6 · claim=V03 | 과충전·과방전·과열에는 두 고장이 겹쳐도 보호하는 제어를 적용했고, 셀 내부 단락에는 결함 선별과 물리적 봉쇄로 대비했다. |
| `perseverance_ingenuity_battery` | West et al. 2021 | Battery System Design, Testing, and Operation for the Mars Perseverance Rover and Ingenuity Helicopter | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=E · hyp= · claim= | 로버 전지는 −20 °C 방전에서 용량 기준을 넘었고, 헬리콥터는 비행 전에 전지를 약 20 °C로 예열했다. |
| `miyazawa2025_iss_assb_demo` | Miyazawa et al. 2025 | Space Demonstration of All-Solid-State Lithium-Ion Batteries Aboard the International Space Station | 그 밖의 문헌 (`dem-etc`) | scenario=B,C,D · hyp=H1,H3 · claim=V01,V02 | 히터로 온도를 유지한 궤도 팩은 용량 손실이 작았지만, 지상에서 달의 낮과 밤을 모사한 충방전에서는 용량이 뚜렷이 줄었다. |
| `nasa_spears_2026` | Joe Atkinson 2026 | NASA Develops Batteries to Power Humanity’s Return to Moon | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=D · hyp=H6 · claim=V04 | 미국 항공우주국(NASA)은 −170 °C 노출 뒤에도 셀에 손상이 없었다며 상시 보온 대신 사용 전 예열을 제안했다. |
| `yost2026_nasa_smallsat_soa_power` | Yost · Kempa · Burkhard 외 2026 | State-of-the-Art Small Spacecraft Technology | 분야 지도와 리뷰 (`se-review`) | scenario=B · hyp= · claim=V01,V18 | 상용 리튬이온 셀은 여러 임무에 쓰였지만, 보고서가 전고체전지의 비행 근거로 인용한 것은 국제우주정거장 시험 한 건이다. |
