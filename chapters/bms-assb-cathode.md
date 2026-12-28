# 고체전지 복합양극

전지 진단 · BMS · 장 `bms-assb-cathode` · 논문 37편 · 읽기 카드 37편

> 복합양극 미세구조, 이온 · 전자 수송과 반응 속도, 그 모델과 측정.

## 장 서문 — 복합양극의 접촉 면적은 아직 확산계수나 반응 속도와 따로 재지 못했다

*읽기 카드 20편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-28*

무엇이 복합양극의 방전을 막는지는 도전재 유무, 활물질의 함량과 형상, 전해질의 입계 저항에 따라 전자 전도, 계면 반응, 이온 전도, 입자 내부 확산으로 답이 갈린다. [근거: Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`); Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`); Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]

활물질과 고체전해질의 접촉이 줄면 전압만 낮아지는지 용량까지 줄어드는지는 모형마다 답이 다르다. [근거: Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`); Asheri et al. 2023 (`asheri2023_data-driven-multiscale-ssb-delamination-surrogate`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`)]

접촉 면적 자체도 확산계수를 정해야 나오거나 반응 속도와 곱으로 묶인 값이며, 사이클에 따라 얼마나 줄어드는지 잰 결과는 이 장의 논문에 없다. [근거: Kim D.H. et al. 2017 (`kim2017_infiltration-solution-processable-se-conventional-electrodes`); Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`); Kim J.T. et al. 2023 (`kim2023_argyrodite-coated-ncm-normal-pressure-assb`); Ren et al. 2023 (`ren2023_oxide-ssb-composite-cathode-architecture-perspective`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]

### 무엇이 방전을 막나

병목은 도전재 유무와 활물질 함량에 따라 바뀐다. Neumann A. et al. 2020은 X-선 CT로 재구성한 무탄소 양극을 모의해, 완전히 리튬화된 NMC622의 낮은 전자 전도도를 이용률의 제약으로 꼽았다. Naik K.G. et al. 2022의 모의 양극에서도 탄소가 없으면 전자를 나르는 상의 옴 강하가 주 저항이었다. 탄소-바인더를 넣으면 활물질이 적을 때는 활성 면적이 모자라 반응 저항이, 많을 때는 고체전해질의 이온 저항이 주 저항이 된다고 원문은 적었다. 두 계산에 넣은 NMC622의 전자 전도도는 달라서, Neumann A. et al. 2020에서는 리튬화 동안 1.42×10⁻²에서 1.6×10⁻⁶ S cm⁻¹로 떨어지고 Naik K.G. et al. 2022에서는 충전 상태(SOC)에 따라 변하지 않는다. [근거: Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`); Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`)]

이온 수송이 모자라면 집전체 쪽 활물질이 뒤처진다. Li Z. et al. 2020은 액체 전해질 반쪽 셀의 170 µm NMC811 필름을 깊이별로 회절 측정해, 충전 중 집전체 쪽 층이 절반쯤에서 멈추는 것을 보였다. 원문은 전자가 막혔다면 분리막 쪽이 가장 늦었을 것이라며 이온 수송 한계를 주원인으로 꼽았다. 고체전지를 모의한 Clausnitzer et al. 2023은 산화물 전해질 LLZO의 입계 저항이 3.6 Ω cm²이면 방전이 끝나도 집전체 쪽 활물질의 상당 부분이 초기 농도 근처에 남는다고 적었다. Jiao X. et al. 2023의 계산에서는 고체전해질의 이온 전도도가 5 × 10⁻⁴ S cm⁻¹를 넘으면 활물질 안의 Li 농도 편차가 더 줄지 않았지만, 검토 측은 이 문턱을 다른 전류나 두께로 옮길 수 없다고 본다. [근거: Li Z. et al. 2020 (`li2020_synchrotron-operando-depth-profiling-soc-gradients-thick-nmc811`); Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`); Jiao X. et al. 2023 (`jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm`)]

### 활물질을 얼마나 담나

담을 수 있는 활물질의 양은 전자 경로와 이온 경로가 함께 정한다. Bielefeld A. 2023은 활물질이 68 vol%를 넘으면 도전재가 필요 없다는 자신의 앞선 모형 예측을 들었고, 검토 측은 그 문턱의 위치가 시험되지 않았다고 본다. Clausnitzer et al. 2023은 LCO와 LLZO의 소결 양극을 모의해, LCO가 고상 부피의 70 %를 넘으면 이온 수송 망이 사라진다고 적었다. 탄소-바인더를 넣은 Naik K.G. et al. 2022의 모의는 활물질 65−75 wt %를 선호 영역으로 들었지만, 검토 측은 영역을 나눈 기준이 인쇄되지 않았다고 본다. 우리는 고체산화물 연료전지용인 Chen D. et al. 2013의 연결 확률 식에 NCM622 양극의 조성을 넣어, 활물질이 커질수록 연결이 줄어드는 방향은 맞지만 세 입도의 불활성 분율을 동시에 맞추는 고체전해질 입도는 없다고 확인했다. [근거: Chen D. et al. 2013 (`chen2013_sofc-miec-composite-electrode-percolation-theory`); Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`); Bielefeld A. 2023 (`bielefeld2023_useful-models-ssb-simplicity-perspective`); Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`)]

고체전해질의 입도는 접촉과 이온 경로를 반대로 움직인다. Wang Y. et al. 2024는 임피던스 반원 두 개를 전해질 망과 활물질 계면에 배정하고, 큰 입자만 쓰면 망 저항이 작고 계면 저항이 크며 작은 입자만 쓰면 반대라고 적었다. 두 입도를 섞은 양극이 고율에서 앞섰지만, 검토 측은 원문이 까닭으로 든 굴곡도가 잰 값이 아니라고 본다. Yanev et al. 2024의 고함량 단결정 양극은 0.1 C에서 14 mAh g⁻¹를 냈고, 전해질을 분쇄하면 92 mAh g⁻¹를 냈다. Clausnitzer et al. 2023의 모의에서는 입계 저항이 작을 때 작은 LLZO와 작은 활물질의 조합이 가장 나았고, 클 때는 큰 LLZO가 조금 나았지만 최고 정규화 용량이 0.23에 그쳤다. [근거: Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`); Wang Y. et al. 2024 (`wang2024_fast-kinetics-hierarchical-catholyte-anode-design-ssb`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]

### 반응인가 확산인가

계면 반응의 빠르기는 활물질과 충전 상태에 따라 자릿수가 달라진다. Miß et al. 2022는 두께를 바꾼 복합양극의 임피던스를 전송선 모델과 대조해 교환전류밀도를 LCO 25.8 A m⁻², NMC 0.11 A m⁻²로 구했다. 검토 측은 두 재료 사이의 비는 성립하지만 절대값은 면적 규약에 따라 움직인다고 본다. Park J. et al. 2021은 액체 전해질 반쪽 셀의 NMC111에서 탈리튬될수록 교환전류가 커진다고 보고, 빠른 탈리튬에서만 회절 봉우리가 둘로 갈리는 까닭을 이 반응으로 설명했다. 신품 NMC111에서도 계면 저항이 충전 상태에 따라 ×100 움직이므로, 우리의 임피던스 판정에서는 신품의 교환전류 기준선을 먼저 빼야 한다. [근거: Park J. et al. 2021 (`park2021_fictitious-phase-separation-electro-autocatalysis-layered-oxides`); Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`)]

Park J. et al. 2021이 확산을 배제한 대상은 봉우리 갈림이고, 고체전지의 방전 용량을 본 실험은 입자 안 확산을 병목으로 꼽았다. Yanev et al. 2024는 방전율에 따른 용량 감쇠의 지수가 1.0에 가까우면 저항성 제한, 0.5에 가까우면 확산성 제한으로 읽었다. 원문은 단결정 NCM811이 많은 양극에서 전해질과 닿는 면이 좁아 입자 내부 확산이 방전을 제한한다고 해석했다. 검토 측은 전극에 분포한 이온 저항도 확산과 같은 초기 응답을 낼 수 있어, 감쇠 지수만으로 병목이 활물질 안에 있다고 특정할 수 없다고 본다. Sinzig et al. 2024의 두 모델은 모두 이온 전도도의 영향을 가장 크게 냈지만, 확산계수의 영향은 3차원 분해 모델에만 나타나고 균질화 P2D 모델은 거의 예측하지 않았다. [근거: Park J. et al. 2021 (`park2021_fictitious-phase-separation-electro-autocatalysis-layered-oxides`); Sinzig et al. 2024 (`sinzig2024_p2d-validity-ssb-global-sensitivity`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]

### 접촉 면적을 쟀는가

보고된 피복률은 영상으로 잰 값이 아니라 정전류 간헐 적정법(GITT)의 전압 응답에서 거꾸로 구한 값이다. Kim D.H. et al. 2017은 고체전해질 용액을 스며들게 한 전극에서 61 %를, Kim J.T. et al. 2023은 Li₆PS₅Cl을 입힌 NCM523 전극에서 83.9 %를 얻었다. Yanev et al. 2024에서 분쇄하지 않은 전해질을 쓴 단결정 양극은 활물질 함량을 높이자 추정값이 85.2 %에서 3.1 %로 줄었다. 세 논문의 값은 모두 활물질의 확산계수를 정해 두어야 나온다. 첫 충전 용량이 Kim D.H. et al. 2017에서는 대조 전극보다 작고 Kim J.T. et al. 2023에서는 대조 전극과 같아서, 검토 측은 두 논문의 용량 이득을 접촉이 늘어난 결과로 단정하지 않는다. [근거: Kim D.H. et al. 2017 (`kim2017_infiltration-solution-processable-se-conventional-electrodes`); Kim J.T. et al. 2023 (`kim2023_argyrodite-coated-ncm-normal-pressure-assb`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]

모형 안에서 접촉 면적은 반응 속도와 곱으로 묶여 있다. Miß et al. 2022는 입자를 완전구로 보고 면적을 계산해 접촉 분율을 1로 두었고, 검토 측은 보고된 교환전류밀도를 참값에 접촉 분율이 곱해진 값으로 본다. 검토 측에 따르면 Li et al. 2024의 모델에서도 양극 접촉 분율 0.4938을 줄이고 그만큼 속도 상수를 키우면 전압 곡선이 그대로다. Naik K.G. et al. 2022는 반응 항에서 활성 면적만 바꿨는데, 검토 측은 속도 상수를 작게 넣어도 같은 출력이 나온다고 본다. Bielefeld A. 2023은 매개변수를 데이터에 맞추는 대신 입력을 재라고 권하지만, 검토 측은 잰 입력도 다시 역문제를 거친다고 본다. [근거: Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`); Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`); Bielefeld A. 2023 (`bielefeld2023_useful-models-ssb-simplicity-perspective`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`)]

### 접촉 손실과 계면층

접촉 손실이 깎는 것은 어느 접촉을 어떻게 끊었느냐에 따라 다르다. Neumann A. et al. 2020의 모의에서 활물질 표면의 박리는 고율 과전압을 키울 뿐 저율 용량을 줄이지 않았고, 집전체와의 전자 접촉을 줄이면 전압은 거의 그대로인데 용량이 줄었다. Li et al. 2024도 0.4 C 모의 방전에서 양극과 음극의 접촉 분율을 함께 줄이면 전압은 낮아지지만 용량의 끝점은 거의 그대로라고 적고, 그 까닭을 입자 표면에 전류를 고르게 준 가정에서 찾았다. Schmidt C.P. et al. 2024에서는 박리를 무시하면 92.5%이던 0.5 C 충전 끝의 SOC가 박리를 접촉 역학으로 풀자 89.4%로 낮아졌고, 검토 측은 두 계산의 전압 차에서 큰 몫이 입자 안에 Li가 남는 농도 분극이라고 본다. Asheri et al. 2023은 계면 손상만큼 반응 면적을 줄이자 방전이 일찍 끝났다고 적었지만, 검토 측은 이 식이 반응에 참여하는 활물질의 분율을 줄인 것과 같다고 해석했다. [근거: Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`); Asheri et al. 2023 (`asheri2023_data-driven-multiscale-ssb-delamination-surrogate`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`)]

커진 양극 저항은 계면층으로도 접촉 손실로도 읽힌다. Koerver R. et al. 2017은 NCM811 양극의 β-Li₃PS₄가 4.3 V 위에서 산화해, 충전 상태에 따라 저항이 바뀌는 계면층을 만든다고 적었다. Zhang W. et al. 2017은 전자 경로를 주는 탄소 도전재가 황화물 전해질 LGPS의 산화도 돕는다고 보았고, 탄소를 늘릴수록 첫 충전 뒤에 생긴 계면 저항이 154 Ω까지 커졌다. Neumann A. et al. 2020은 표면 박리를 넣은 모의가 사이클 뒤의 실측 임피던스와 닮았지만, 부동태 상이 생긴 경우와 모의로 가를 수 없다고 적었다. 우리가 Koerver R. et al. 2017의 양극 임피던스를 사이클 순서로 늘어놓으면, 4.6 V와 5.0 V 셀에서 노화로 커진 몫은 저항이 오를 때 정전용량이 줄지 않아 접촉 면적 손실이 아닌 저항형 변화로 읽힌다. [근거: Koerver R. et al. 2017 (`koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps`); Zhang W. et al. 2017 (`zhang2017_carbon-additives-lgps-ssb-decomposition`); Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 완전 리튬화 NMC622 전자 전도도(입력) | 1.6×10⁻⁶ S cm⁻¹ | Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`) |
| 도전재가 필요 없는 활물질 분율 예측 | 68 vol% | Bielefeld A. 2023 (`bielefeld2023_useful-models-ssb-simplicity-perspective`) |
| LCO 복합양극 교환전류밀도, 389 MPa | 25.8 A m⁻² | Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`) |
| NMC 복합양극 교환전류밀도, 389 MPa | 0.11 A m⁻² | Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`) |
| 고함량 단결정 양극의 피복률 추정값 | 3.1 % | Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`) |
| 신품 NCM811 양극의 접촉 분율(모형) | 0.4938 | Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`) |
| 박리를 푼 모형의 0.5 C 충전 끝 SOC | 89.4% | Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`) |
| 탄소 5.7 wt% 셀의 새 계면 저항 | 154 Ω | Zhang W. et al. 2017 (`zhang2017_carbon-additives-lgps-ssb-decomposition`) |

### 아직 열린 문제

- 사이클을 따라 접촉이 얼마나 줄고 압력이 이를 얼마나 막는지 잰 값이 없다. Ren et al. 2023의 산화물 양극 정리에는 직접 잰 측정이 없고, Yanev et al. 2024는 형성 직후의 양극을 비교했다. Schmidt C.P. et al. 2024의 압력 효과는 입자 하나를 푼 모의이며, Kim J.T. et al. 2023은 코인셀의 하중 값을 적지 않았다. [근거: Kim J.T. et al. 2023 (`kim2023_argyrodite-coated-ncm-normal-pressure-assb`); Ren et al. 2023 (`ren2023_oxide-ssb-composite-cathode-architecture-perspective`); Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]
- 커진 저항과 용량 손실에서 계면층과 접촉 손실의 몫이 정해지지 않았다. Koerver R. et al. 2017은 계면층의 두께와 전하를 재지 않았고, Zhang W. et al. 2017의 무탄소 대조는 앞선 논문 자료와 겹친다고 검토 측은 본다. Ren et al. 2023이 첫 사이클 감소를 산화로, 이후를 접촉 피로로 돌린 배정도 인용한 황화물 원전과 정반대라고 검토 측은 본다. [근거: Koerver R. et al. 2017 (`koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps`); Zhang W. et al. 2017 (`zhang2017_carbon-additives-lgps-ssb-decomposition`); Ren et al. 2023 (`ren2023_oxide-ssb-composite-cathode-architecture-perspective`)]
- 전자 경로가 끊긴 입자와 활물질 자체의 손실을 가를 방법이 정해지지 않았다. Li et al. 2024의 모델에는 입자 단절을 나타낼 변수가 따로 없고, Sinzig et al. 2024의 P2D는 비연결 입자의 몫을 재현하지 못한다. 우리는 용량에서 역산하지 않은 구조 관측이 따로 필요하다고 본다. [근거: Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Sinzig et al. 2024 (`sinzig2024_p2d-validity-ssb-global-sensitivity`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]
- 모형이 낸 문턱과 순위를 같은 재료의 실험으로 확인하는 일이 남았다. Jiao X. et al. 2023, Schmidt C.P. et al. 2024, Sinzig et al. 2024에는 실험 대조가 없다. Clausnitzer et al. 2023은 LCO와 LLZO의 계산을 NMC622와 Li₆PS₅Cl의 자료와 견줬다. [근거: Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`); Jiao X. et al. 2023 (`jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm`); Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`); Sinzig et al. 2024 (`sinzig2024_p2d-validity-ssb-global-sensitivity`)]

### 먼저 읽을 논문

1. Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`) — 전자 전도의 한계, 집전체 접촉, 표면 박리를 같은 구조에서 차례로 따져, 세 요인이 방전 곡선에 남기는 차이를 먼저 익힐 수 있다.
2. Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`) — 실험으로 저율 용량과 고율 손실을 나누는 방법과, 저율 평탄부가 없으면 둘을 따로 정하지 못한다는 한계를 함께 보여 준다.
3. Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`) — 접촉 분율이 전압 모델의 어느 식에 들어가는지 적혀 있어, 접촉과 반응 속도가 곱으로 묶이는 까닭을 확인할 수 있다.
4. Koerver R. et al. 2017 (`koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps`) — 접촉 손실이 아니라 계면층이 저항을 키우는 경우를 상한 전압별 임피던스와 XPS로 보인 실험이다.
5. Bielefeld A. 2023 (`bielefeld2023_useful-models-ssb-simplicity-perspective`) — 복합양극 모형을 네 부류로 나누고 입력과 출력을 표시해, 나머지 모형 논문이 무엇을 넣고 무엇을 내는지 가늠하게 한다.

## 이 장의 논문 (37편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `chen2013_sofc-miec-composite-electrode-percolation-theory` | Chen D. et al. 2013 | Percolation Theory in Solid Oxide Fuel Cell Composite Electrodes with a Mixed Electronic and Ionic Conductor | LSCF와 YSZ 복합 공기극의 반응 자리와 이온 전도도를 좌표수 평균장 해석식으로 계산했지만, 검증은 선행 편에 맡겼다. |
| `kim2017_infiltration-solution-processable-se-conventional-electrodes` | Kim D.H. et al. 2017 | Infiltration of Solution-Processable Solid Electrolytes into Conventional Li-Ion-Battery Electrodes for All-Solid-State Li-Ion Batteries | Li₆PS₅Cl 용액을 시판형 LCO·흑연 전극에 침투시켜 전고체 전지를 구동했으나, 접촉 개선의 정량 근거는 위임된 GITT 피복률뿐이다. |
| `koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps` | Koerver R. et al. 2017 | Redox-active cathode interphases in solid-state batteries | β-Li₃PS₄는 NCM811 양극에서 4.3 V를 넘으면 산화해 충전 상태에 따라 저항이 바뀌는 계면층을 만들고, 분해는 집전체 쪽에 몰린다. |
| `tian2017_contact_area_loss_assb_simulation` | Tian · Qi 2017 | Simulation of the Effect of Contact Area Loss in All-Solid-State Li-Ion Batteries | 박막 셀에서 용량 손실은 접촉 손실을 거의 그대로 따르고, 거칠어진 계면은 20에서 60 MPa로 압력을 올리면 접촉 70 %를 되찾는다고 계산했다. |
| `zhang2017_carbon-additives-lgps-ssb-decomposition` | Zhang W. et al. 2017 | The Detrimental Effects of Carbon Additives in Li10GeP2S12-Based Solid-State Batteries | 복합양극에 넣은 탄소는 LGPS 산화를 도와 절연성 황 생성물을 쌓고, 계면 저항을 키우며 수명을 줄인다. |
| `zhang2017_lco_lgps_composite_cathode_mass_ratio_rate_interfacial_impedance` | Zhang et al. 2017 | Interfacial Processes and Influence of Composite Cathode Microstructure Controlling the Performance of All-Solid-State Lithium Batteries | LiCoO₂가 많은 80 : 20은 저율에서, 전해질을 늘린 60 : 40은 10 C에서 용량이 가장 높아, 고에너지와 고출력에 맞는 조성이 서로 다르다. |
| `hlushkou2018_void_space_ion_transport_assb_cathode` | Hlushkou et al. 2018 | The influence of void space on ion transport in a composite cathode for all-solid-state batteries | void 13.2 vol%가 SE 상을 가늘고 굽은 통로로 나눠 τ_diff를 1.27에서 1.74로 올린다. |
| `nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch` | Nam et al. 2018 | Toward practical all-solid-state lithium-ion batteries with high energy density and safety: Comparative study for electrodes fabricated by dry- and slurry-mixing processes | 같은 조성에서 바인더 슬러리 시트는 무바인더 손혼합 전극보다 고체 전해질 피복률과 0.1C 용량이 낮고, 예비 혼합은 저율에서만 이를 덜어 준다. |
| `strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation` | Strauss et al. 2018 | Impact of Cathode Material Particle Size on the Capacity of Bulk-Type All-Solid-State Batteries | 탄소 없는 NCM622와 β-Li₃PS₄ 복합 양극에서는 2차 입자가 작을수록 입자 사이 전자 경로가 이어져 비활성 입자가 줄고 용량이 커진다. |
| `bielefeld2019_microstructural_modeling_composite_cathode` | Bielefeld et al. 2019 | Microstructural Modeling of Composite Cathodes for All-Solid-State Batteries | 작은 AM 입자와 낮은 공극률이 이온·전자 클러스터 연결을 돕고, 두께는 얇은 전극에서만 겉보기 차이를 낸다. |
| `shi2019_high_am_loading_particle_size_assb` | Shi et al. 2019 | High Active Material Loading in All‐Solid‐State Battery Electrode via Particle Size Optimization | 양극 이용률은 CAM 로딩과 입자 크기비 λ에 함께 달리고, 고로딩에서는 SE를 CAM보다 작게 하는 것이 가장 결정적이다. |
| `bielefeld2020_effective_ionic_conductivity_binder` | Bielefeld et al. 2020 | Modeling Effective Ionic Conductivity and Binder Influence in Composite Cathodes for All-Solid-State Batteries | 연속체 전도 계산으로 AM 분율, 입경, 공극, 바인더가 유효 이온전도도와 τ²를 좌우함을 정량했다. |
| `li2020_synchrotron-operando-depth-profiling-soc-gradients-thick-nmc811` | Li Z. et al. 2020 | Synchrotron Operando Depth Profiling Studies of State-of-Charge Gradients in Thick Li(Ni0.8Mn0.1Co0.1)O2 Cathode Films | 170 µm NMC811 필름을 깊이별로 회절해 보니 이온 수송 한계로 집전체 쪽 층이 늦고, 방전 초기에도 충전을 이어 갔다. |
| `neumann2020_interfacial-effects-thiophosphate-assb-model` | Neumann A. et al. 2020 | Analysis of Interfacial Effects in All-Solid-State Batteries with Thiophosphate Solid Electrolytes | CT 기반 3D 모의에서 이용률을 막은 것은 리튬화된 NMC622의 낮은 전자 전도도였고, 표면 박리는 고율 과전압만 키웠다. |
| `barai2021_delamination_cathode_llzo_multiscale` | Barai et al. 2021 | Investigation of Delamination-Induced Performance Decay at the Cathode/LLZO Interface | 박리는 양극 SOC 변화에 따른 수축 하나로 생기고, 그 세기는 Li 부분몰부피와 전해질 영률이 정한다. |
| `minnmann2021_jes_charge_transport_bottlenecks` | Minnmann et al. 2021 | Editors’ Choice—Quantifying the Impact of Charge Transport Bottlenecks in Composite Cathodes of All-Solid-State Batteries | EIS-TLM으로 NCM-622/Li₆PS₅Cl 양극의 부분 전도도와 τ²를 재어, 비용량 최적이 두 병목 사이인 42 vol% CAM 근처임을 보였다 |
| `neumann2021_garnet_3d_structure_grain_boundaries_li_transport` | Neumann et al. 2021 | Effect of the 3D Structure and Grain Boundaries on Lithium Transport in Garnet Solid Electrolytes | 입계를 입자 사이 복셀 면의 계면 조건으로 넣어야 다공 garnet의 유효 이온전도도 감소가 실험 자릿수에 다가간다. |
| `park2021_fictitious-phase-separation-electro-autocatalysis-layered-oxides` | Park J. et al. 2021 | Fictitious phase separation in Li layered oxides driven by electro-autocatalysis | NMC 층상 산화물의 겉보기 두 상은 탈리튬될수록 커지는 교환전류가 빠른 충전 중 입자 사이에 만드는 동적 인공물이다. |
| `bielefeld2022_li_kinetics_morphology_voids_fem_composite_cathode` | Bielefeld et al. 2022 | Influence of Lithium Ion Kinetics, Particle Morphology and Voids on the Electrochemical Performance of Composite Cathodes for All-Solid-State Batteries | 맞춘 값 없는 3D FEM에서 충전 곡선 모양은 SOC 의존 D̃_Li와 j₀가 정했고, 과전압은 큰 입자와 큰 공극이 키웠다. |
| `minnmann2022_designing_cathodes_solidstate` | Minnmann et al. 2022 | Designing Cathodes and Cathode Active Materials for Solid‐State Batteries | 고체전지 복합양극은 CAM과 SE의 함량, 입자 크기, 분포, 계면을 함께 맞춰야 한다는 정성 설계 지침을 제시한다. |
| `miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb` | Miß et al. 2022 | Which Exchange Current Densities Can Be Achieved in Composite Cathodes of Bulk-Type All-Solid-State Batteries? A Comparative Case Study | 389 MPa에서 두께 가변 TLM으로 구한 교환전류밀도는 LCO 25.8, NMC 0.11 A m⁻²이고, 절대값은 면적 규약에 걸린다. |
| `naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map` | Naik K.G. et al. 2022 | Kinetics or Transport: Whither Goes the Solid-State Battery Cathode? | 모의 복합양극에서 AM이 적으면 활성 면적 부족이, 많으면 SE 굴곡도가 주 저항이 되어 중간 조성이 낫다고 원문은 적었다. |
| `sakka2022_operando_xct_pressure_porosity_tortuosity_anisotropy_ncm111_lgps` | Sakka et al. 2022 | Pressure dependence on the three-dimensional structure of a composite electrode in an all-solid-state battery | 일축으로 누를수록 기공이 줄고 NCM과 LGPS의 접촉이 늘어 전하 이동 저항이 줄지만, 옆에서 미는 힘이 없어 NCM 옆면의 틈은 남는다. |
| `asheri2023_data-driven-multiscale-ssb-delamination-surrogate` | Asheri et al. 2023 | Data-driven multiscale simulation of solid-state batteries via machine learning | 입자 계산을 신경망으로 대신한 셀 모형에서는 계면 파괴 에너지가 낮을수록 손상이 빨리 자라 같은 전류에서 방전이 일찍 끝났다. |
| `bielefeld2023_useful-models-ssb-simplicity-perspective` | Bielefeld A. 2023 | How to Develop Useful Models for Solid-State Batteries – A Plea for Simplicity and Interdisciplinary Cooperation | 적합 대신 신뢰할 입력을 재라는 처방과 단순성 호소를 담은 의견 논문이며, 식별성 진단은 단계로 두지 않는다. |
| `clausnitzer2023_optimizing-composite-cathode-structure-resolved` | Clausnitzer et al. 2023 | Optimizing the Composite Cathode Microstructure in All-Solid-State Batteries by Structure-Resolved Simulations | 입계 저항이 커지면 최적 CAM 분율이 낮아지고 용량이 크게 줄며, 입자 크기를 바꿔 얻는 이득은 작아진다. |
| `jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm` | Jiao X. et al. 2023 | Insight of electro-chemo-mechanical process inside integrated configuration of composite cathode for solid-state batteries | 모형은 약 2 GPa의 soft SE와 5 × 10⁻⁴ S cm⁻¹의 이온 전도도를 지침으로 내놓았으나, 그 근거는 계면 불파괴 가정에 묶여 있다. |
| `kim2023_argyrodite-coated-ncm-normal-pressure-assb` | Kim J.T. et al. 2023 | An argyrodite sulfide coated NCM cathode for improved interfacial contact in normal-pressure operational all-solid-state batteries | 입도를 줄인 Li₆PS₅Cl을 NCM523에 약 30 nm로 입히자, 추가 운전 압력이 없는 코인셀에서 용량과 유지율이 올랐다. |
| `ren2023_oxide-ssb-composite-cathode-architecture-perspective` | Ren et al. 2023 | Oxide-Based Solid-State Batteries: A Perspective on Composite Cathode Architecture | LLZO 복합양극의 접촉 손실이 사이클에 따라 어떻게 변하는지는 측정도 모델도 없고, 자체 P2D 계산도 접촉이 완전하다고 가정했다. |
| `schlautmann2023_se_particle_size_composite_transport` | Schlautmann et al. 2023 | Impact of the Solid Electrolyte Particle Size Distribution in Sulfide‐Based Solid‐State Battery Composites | Li₆PS₅Cl 입도를 줄이면 무탄소 NCM811 복합양극의 공극이 줄어 이온전도와 용량이 오르지만, 전자전도는 거의 그대로다. |
| `stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity` | Stavola et al. 2023 | Lithiation Gradients and Tortuosity Factors in Thick NMC111-Argyrodite Solid-State Cathodes | 후막 무탄소 NMC111–LPSC 양극은 C/10에서도 두께 방향 반응 분포가 크고, CAM 70과 80 wt% 사이에서 먼저 반응하는 쪽이 뒤집힌다. |
| `li2024_assb-composite-cathode-model-contact-area-edl` | Li et al. 2024 | Modeling of an all-solid-state battery with a composite positive electrode | 0.4 C 모의 방전에서 양극과 음극의 접촉 분율을 함께 줄이면 전압 곡선은 낮아졌지만 방전 용량의 끝점은 거의 그대로였다. |
| `schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode` | Schmidt C.P. et al. 2024 | An Electro-Chemo-Mechanic Model Resolving Delamination between Components in Complex Microstructures of Solid-State Batteries | Nitsche 접촉으로 박리를 해상한 모형에서 박리는 전달 전하를 줄이고, 예압이 클수록 박리가 늦고 작다. |
| `sinzig2024_p2d-validity-ssb-global-sensitivity` | Sinzig et al. 2024 | Analysis of the Validity of P2D Models for Solid-State Batteries in a Large Parameter Range | 균질화 P2D는 이온전도도의 영향은 따라가지만, 확산계수의 영향과 resolved의 비연결 입자 몫을 재현하지 못한다. |
| `wang2024_fast-kinetics-hierarchical-catholyte-anode-design-ssb` | Wang Y. et al. 2024 | Fast Kinetics Design for Solid-State Battery Device | SE 입도 혼합 양극과 SE를 섞은 Si 음극으로 고적재 고체전지가 3–5 C에서 수천 사이클을 돌았다. |
| `yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode` | Yanev et al. 2024 | Quantifying Resistive and Diffusive Kinetic Limitations of Thiophosphate Composite Cathodes in All-Solid-State Batteries | 방전 곡선에서 저율 용량과 고율 손실을 나눴지만, 저율에서 용량이 평탄해지지 않으면 두 몫을 따로 정하기 어렵다. |
| `tailored_cathode_microstructure_low_pressure_assb` | Zhou et al. 2025 | Tailored Cathode Composite Microstructure Enables Long Cycle Life at Low Pressure for All-Solid-State Batteries | LPSC를 ~1 µm로 잘게 만들면 NCM811을 고르게 덮어 2 MPa 작동압에서도 100 사이클 뒤 85.6 %를 유지한다. |
