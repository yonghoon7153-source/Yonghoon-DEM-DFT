# 고체전지 복합양극

전지 진단 · BMS · 장 `bms-assb-cathode` · 논문 38편 · 읽기 카드 36편

> 복합양극 미세구조, 이온 · 전자 수송과 반응 속도, 그 모델과 측정.

## 장 서문 — 복합양극의 접촉 손실은 아직 다른 손실과 갈리지 않는다

*읽기 카드 21편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

고체전지 복합양극의 용량과 율을 막는 것이 이온 수송인지, 전자 수송인지, 계면 반응인지, 접촉인지를 실험과 계산이 함께 묻는다. [근거: `zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb`; Li Z. et al. 2020 (`li2020_synchrotron-operando-depth-profiling-soc-gradients-thick-nmc811`); Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`); Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`); Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]

조성에 따라 한계가 바뀐다는 방향은 여러 편이 같다. 그러나 교환전류밀도와 피복률처럼 계면을 재는 값은 반응 면적과 곱으로 묶여 있어 따로 정해지지 않았다. [근거: `zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb`; Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`); Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`); Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`); Kim J.T. et al. 2023 (`kim2023_argyrodite-coated-ncm-normal-pressure-assb`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`)]

사이클에 따른 접촉 손실은 직접 잰 측정이 없다. 모형마다 그 손실을 전압, 용량, 활물질 분율 가운데 다른 자리에 넣는다. [근거: Ren et al. 2023 (`ren2023_oxide-ssb-composite-cathode-architecture-perspective`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Asheri et al. 2023 (`asheri2023_data-driven-multiscale-ssb-delamination-surrogate`); Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`); Sinzig et al. 2024 (`sinzig2024_p2d-validity-ssb-global-sensitivity`)]

### 조성과 한계의 전환

활물질이 적으면 반응 면적과 전자 연결이 모자라고, 많으면 고체전해질의 이온 경로가 끊긴다는 방향은 실험과 계산이 같다. LCO 조성을 바꾼 Zhang et al. 2017은 도전재 없는 양극에서 LCO가 50 wt%를 넘어야 잘 작동한다고 적었다. Naik et al. 2022는 확률 미세구조 모의에서 AM 65−75 wt %를 선호 영역으로 제시했다. Clausnitzer et al. 2023의 소결 LLZO 모의에서는 SVF_LCO가 70 %를 넘으면 이온 퍼콜레이션 망이 사라졌다. Bielefeld 2023이 예시한 전도망 모형은 CAM 분율 68 vol% 위에서 도전재가 필요 없다고 예측했다. [근거: `zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb`; Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`); Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`); Bielefeld A. 2023 (`bielefeld2023_useful-models-ssb-simplicity-perspective`)]

최적 조성의 위치는 어느 편에서도 정량으로 서지 않는다. 검토 측은 LCO 조성을 바꾼 Zhang et al. 2017의 조성당 셀이 하나이고, 저율 최대 용량은 80:20, 고율 최대 용량은 60:40에서 나왔다고 본다. Naik et al. 2022의 영역 지도는 경계 기준이 인쇄되지 않았고, 검토 측은 '동역학 한계'가 활성 면적 입력의 배정에 가깝다고 본다. Bielefeld 2023의 예측도 검토 측은 탄소가 필요 없다는 방향만 맞고 문턱 위치는 시험되지 않았다고 본다. SOFC 공기극을 다룬 Chen et al. 2013에서 고체전지로 옮길 수 있는 것은 활물질이 고체전해질보다 커질수록 연결이 준다는 방향뿐이라고 검토 측은 본다. [근거: `zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb`; Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`); Bielefeld A. 2023 (`bielefeld2023_useful-models-ssb-simplicity-perspective`); Chen D. et al. 2013 (`chen2013_sofc-miec-composite-electrode-percolation-theory`)]

### 이온인가 전자인가

두꺼운 전극에서 집전체 쪽이 덜 쓰인다는 관측은 여러 편이 같지만, 그 원인을 이온과 전자 가운데 어디에 두는지는 갈린다. Li et al. 2020은 170 microns NMC811 필름에서 집전체 쪽 층이 늦은 것을 이온 수송 한계로 읽었다. Neumann et al. 2020은 CT 기반 모의에서 리튬화된 NMC622의 전자 전도도가 1.6×10⁻⁶ S cm⁻¹까지 떨어져 집전체 가까이에서 전자가 막힌다고 보았다. Li et al. 2020은 액체 전해질 반쪽 셀이고 Neumann et al. 2020은 탄소 없는 황화물 복합 양극이어서, 두 결과는 같은 조건의 비교가 아니다. [근거: Li Z. et al. 2020 (`li2020_synchrotron-operando-depth-profiling-soc-gradients-thick-nmc811`); Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`)]

모의 연구들도 무엇이 율을 막는지를 서로 다른 입력과 조건에서 정했다. Naik et al. 2022는 무탄소 양극에서 AM 전자 전도도를 올리면 용량 개선이 0.01 S/m 너머에서 포화한다고 적었다. Clausnitzer et al. 2023의 원문은 율 제한이 주로 이온 전도에서 온다고 적었지만, 검토 측은 Fig. S4에서 SVF 60 % 이하이면 전자전도도가 더 낮게 읽힌다고 본다. Jiao et al. 2023은 이온 전도도 5 × 10−4 S cm−1 위에서 반응 균일화가 멈춘다고 적었다. 검토 측은 전류와 C-rate가 인쇄되지 않아 이 문턱을 다른 조건으로 옮길 수 없다고 본다. [근거: Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`); Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`); Jiao X. et al. 2023 (`jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm`)]

### 면적과 속도의 곱

계면 반응 속도로 보고된 값은 반응 면적과 곱으로 묶여 있고, 둘을 따로 정한 편은 없다. Miß et al. 2022는 389 MPa에서 두께 가변 TLM으로 LCO 25.8, NMC 0.11 A m⁻²의 교환전류밀도를 구했다. 검토 측은 면적을 완전구 기하 면적으로 넣었으므로 이 값이 참 교환전류밀도와 접촉 분율의 곱이라고 본다. Li et al. 2024의 모형에서도 양극 접촉 분율과 반응 속도 상수가 과전압 식에 곱으로만 들어가, 검토 측은 전압으로 면적을 알아낼 수 없다고 본다. 검토 측은 Park et al. 2021의 액체 반쪽 셀 결과에서도 j₀의 조성 기울기만 견고하고 절대값은 추출 방식에 따라 다르다고 본다. [근거: Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Park J. et al. 2021 (`park2021_fictitious-phase-separation-electro-autocatalysis-layered-oxides`)]

GITT 확산계수로 계산한 고체전해질 피복률도 같은 구조의 숫자다. Kim et al. 2017과 Kim et al. 2023은 이 피복률을 접촉 개선의 정량 근거로 들었다. Kim et al. 2023에서는 첫 충전 용량이 두 셀에서 202.1과 201.9 mAh g⁻¹로 같아, 검토 측은 피복률 차를 정적 접촉이 아니라 분극과 기생 반응 몫으로 읽는다. Yanev et al. 2024의 단결정 양극에서는 활물질 함량을 높이자 피복률 추정값이 85.2 %에서 3.1 %로 줄었다. 검토 측은 세 편 모두 피복률이 가정한 확산계수에 걸려 있어 접촉 면적의 독립 근거가 되지 못한다고 본다. [근거: Kim D.H. et al. 2017 (`kim2017_infiltration-solution-processable-se-conventional-electrodes`); Kim J.T. et al. 2023 (`kim2023_argyrodite-coated-ncm-normal-pressure-assb`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]

### 계면층과 저항 호

황화물 고체전해질은 높은 전위나 탄소와 닿으면 분해해 양극 쪽 저항을 키운다. Koerver et al. 2017은 NCM811과 β-Li₃PS₄ 양극에서 4.3 V 위로 충전하면 계면 저항이 크게 자라고 그 일부가 충전 상태에 따라 오르내린다고 적었다. 탄소 도전재를 다룬 Zhang et al. 2017에서는 C65 5.7 wt%를 넣은 셀의 전체 저항이 무탄소 59.7 Ω에서 220.2 Ω이 되었다. 이 편의 원문은 탄소가 전자 경로를 주어 LGPS 산화를 돕는다고 해석했다. 검토 측은 두 편 모두 분해가 있다는 것은 서지만 계면층의 두께나 양은 정해지지 않았다고 본다. [근거: Koerver R. et al. 2017 (`koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps`); Zhang W. et al. 2017 (`zhang2017_carbon-additives-lgps-ssb-decomposition`)]

임피던스 호를 어느 계면에 붙이는지는 기준극 없이 거동과 문헌으로 정해져, 같은 저항을 두고 해석이 갈린다. LCO 조성을 바꾼 Zhang et al. 2017은 방전 끝 In/SE 저항이 거의 800 Ω에 이르러 첫 사이클 효율을 낮춘다고 결론지었지만, 검토 측은 이 배정에 기준극 검증이 없다고 본다. Koerver et al. 2017의 4.0 V 셀에서 양극 계면 저항이 105 Ω에서 58 Ω으로 떨어진 것도, 검토 측은 그 호의 정전용량이 음극 호 자릿수여서 양극 계면층의 것이라는 근거가 약하다고 본다. Wang et al. 2024는 두 호를 전극 안 이온 전도와 계면으로 나눠 SE 입도 혼합의 효과를 설명했다. 검토 측은 굴곡도 값이 없고 Ea 산술이 재현되지 않는다고 본다. [근거: `zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb`; Koerver R. et al. 2017 (`koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps`); Wang Y. et al. 2024 (`wang2024_fast-kinetics-hierarchical-catholyte-anode-design-ssb`)]

### 접촉 손실의 모형화

접촉 손실을 모형에 넣는 자리가 편마다 달라, 같은 이름의 손실이 전압, 용량, 율 가운데 다른 곳에 나타난다. Li et al. 2024의 0.4 C 모의 방전에서는 접촉 분율을 낮추면 전압 곡선만 낮아지고 방전 용량의 끝점은 거의 그대로였다. Neumann et al. 2020의 모의에서는 표면 박리가 고율 과전압을 키우고, 집전체 접촉 손실은 저율 용량을 깎았다. Asheri et al. 2023은 반응 면적에 1 − ⟨d⟩를 곱해 박리를 넣었고, 검토 측은 이것이 반응에 참여하는 활물질 분율을 줄인 것과 같다고 본다. Schmidt et al. 2024의 Nitsche 접촉 모형에서는 충전 끝 SoC가 mesh tying의 92.5%보다 낮은 89.4%였고, 검토 측은 그 결손의 큰 몫을 입자 안 농도 분극으로 본다. [근거: Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`); Asheri et al. 2023 (`asheri2023_data-driven-multiscale-ssb-delamination-surrogate`); Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`)]

연결이 끊긴 입자와 사이클에 따른 접촉 변화는 모형에도 측정에도 거의 비어 있다. Sinzig et al. 2024의 resolved 모형은 전자 연결 입자 몫이 0.93이고, 검토 측은 큰 이온전도도에서 P2D와 남는 오프셋을 이 비연결 몫으로 본다. Jiao et al. 2023의 3D 모형은 양극 입자와 SE 계면을 불파괴로 가정했고, 검토 측은 탄성률이 방전에 무관하다는 결론이 이 가정에서 구성상 나온다고 본다. Ren et al. 2023은 퍼콜레이션과 기계적 열화를 연결한 실험 연구가 아직 없다고 적었고, 자체 P2D 계산도 접촉이 완전하다고 가정했다. 검토 측은 Asheri et al. 2023의 손상 대리모형도 반복 충방전에서 쌓이는 손상을 예측할 수 없다고 본다. [근거: Sinzig et al. 2024 (`sinzig2024_p2d-validity-ssb-global-sensitivity`); Jiao X. et al. 2023 (`jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm`); Ren et al. 2023 (`ren2023_oxide-ssb-composite-cathode-architecture-perspective`); Asheri et al. 2023 (`asheri2023_data-driven-multiscale-ssb-delamination-surrogate`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| NMC 교환전류밀도(LPSI, 389 MPa) | 0.11 A m⁻² | Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`) |
| LCO 교환전류밀도(LPSI, 389 MPa) | 25.8 A m⁻² | Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`) |
| 완전 리튬화 NMC622 전자 전도도 입력 | 1.6×10⁻⁶ S cm⁻¹ | Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`) |
| 모의 선호 AM 조성(CBD 1−4 wt %) | 65−75 wt % AM | Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`) |
| 5.7 wt% C65 셀의 새 계면 저항 R2 | 154 Ω | Zhang W. et al. 2017 (`zhang2017_carbon-additives-lgps-ssb-decomposition`) |
| sc90 단결정 양극의 피복률 추정값 | 3.1 % | Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`) |
| resolved 모형의 전자 연결 입자 몫 | 0.93 | Sinzig et al. 2024 (`sinzig2024_p2d-validity-ssb-global-sensitivity`) |
| 박리 해상 모형의 충전 끝 SoC | 89.4% | Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`) |

### 아직 열린 문제

- 사이클을 거치며 활물질과 고체전해질의 접촉 분율이 어떻게 줄어드는지 잰 값이 없다. Ren et al. 2023의 사이클 근거는 재인용이고, Li et al. 2024는 신품 셀을, Yanev et al. 2024는 형성 직후 양극을 다뤘다. [근거: Ren et al. 2023 (`ren2023_oxide-ssb-composite-cathode-architecture-perspective`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]
- 접촉 면적과 교환전류밀도를 따로 정할 독립 측정이 없다. TLM 교환전류밀도는 가정한 기하 면적에, GITT 피복률은 가정한 확산계수에 걸려 있다. [근거: Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`); Kim D.H. et al. 2017 (`kim2017_infiltration-solution-processable-se-conventional-electrodes`); Kim J.T. et al. 2023 (`kim2023_argyrodite-coated-ncm-normal-pressure-assb`); Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`)]
- 집전체 쪽 활물질이 늦게 쓰이는 원인을 Li et al. 2020은 이온 수송으로, Neumann et al. 2020은 리튬화된 활물질의 전자 전도로 보았다. Clausnitzer et al. 2023에서도 원문과 검토 측이 이온과 전자 가운데 어느 쪽이 율을 막는지를 다르게 읽는다. [근거: Li Z. et al. 2020 (`li2020_synchrotron-operando-depth-profiling-soc-gradients-thick-nmc811`); Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`); Clausnitzer et al. 2023 (`clausnitzer2023_optimizing-composite-cathode-structure-resolved`)]
- 접촉 손실과 활물질 손실을 가르는 관측이 정해지지 않았다. 검토 측은 Asheri et al. 2023의 면적 감소와 Li et al. 2024의 입자 단절 표현이 활물질 분율 감소와 같은 꼴이 되고, Schmidt et al. 2024의 결손도 고정 컷오프 곡선만 보면 LAM_PE 자리로 읽힐 수 있다고 본다. [근거: Asheri et al. 2023 (`asheri2023_data-driven-multiscale-ssb-delamination-surrogate`); Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`); Schmidt C.P. et al. 2024 (`schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode`)]

### 먼저 읽을 논문

1. Naik K.G. et al. 2022 (`naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map`) — 조성에 따라 동역학, 이온, 전자 저항이 바뀐다는 이 장의 기본 틀과 그 틀의 한계를 한 편에서 볼 수 있다.
2. Neumann A. et al. 2020 (`neumann2020_interfacial-effects-thiophosphate-assb-model`) — CT 미세구조 위에서 전자 전도 한계와 두 가지 접촉 손실 시나리오를 함께 다뤄 다른 모형 편을 읽을 기준이 된다.
3. Miß et al. 2022 (`miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb`) — 교환전류밀도가 면적 규약에 따라 움직이는 사정을 가장 구체적으로 보여 준다.
4. Yanev et al. 2024 (`yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode`) — 율에 따른 용량 곡선에서 이용률과 고율 손실을 나누는 방법과 외삽의 경계를 보여 준다.
5. Li et al. 2024 (`li2024_assb-composite-cathode-model-contact-area-edl`) — 접촉 분율과 반응 속도 상수가 곱으로만 들어가는 문제를 모형 쪽에서 보여 준다.

## 이 장의 논문 (38편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `chen2013_sofc-miec-composite-electrode-percolation-theory` | Chen D. et al. 2013 | Percolation Theory in Solid Oxide Fuel Cell Composite Electrodes with a Mixed Electronic and Ionic Conductor | LSCF와 YSZ 복합 공기극의 반응 자리와 이온 전도도를 좌표수 평균장 해석식으로 계산했지만, 검증은 선행 편에 맡겼다. |
| `kim2017_infiltration-solution-processable-se-conventional-electrodes` | Kim D.H. et al. 2017 | Infiltration of Solution-Processable Solid Electrolytes into Conventional Li-Ion-Battery Electrodes for All-Solid-State Li-Ion Batteries | Li₆PS₅Cl 용액을 시판형 LCO·흑연 전극에 침투시켜 전고체 전지를 구동했으나, 접촉 개선의 정량 근거는 위임된 GITT 피복률뿐이다. |
| `koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps` | Koerver R. et al. 2017 | Redox-active cathode interphases in solid-state batteries | β-Li₃PS₄는 NCM811 양극에서 4.3 V를 넘으면 산화해 충전 상태에 따라 저항이 바뀌는 계면층을 만들고, 분해는 집전체 쪽에 몰린다. |
| `tian2017_contact_area_loss_assb_simulation` | Tian · Qi 2017 | Simulation of the Effect of Contact Area Loss in All-Solid-State Li-Ion Batteries | 박막 셀에서 용량 손실은 접촉 손실을 거의 그대로 따르고, 거칠어진 계면은 20에서 60 MPa로 압력을 올리면 접촉 70 %를 되찾는다고 계산했다. |
| `zhang2017_carbon-additives-lgps-ssb-decomposition` | Zhang W. et al. 2017 | The Detrimental Effects of Carbon Additives in Li10GeP2S12-Based Solid-State Batteries | 복합양극에 넣은 탄소는 LGPS 산화를 도와 절연성 황 생성물을 쌓고, 계면 저항을 키우며 수명을 줄인다. |
| `zhang2017_lco_lgps_composite_cathode_mass_ratio_rate_interfacial_impedance` | Zhang et al. 2017 | Interfacial Processes and Influence of Composite Cathode Microstructure Controlling the Performance of All-Solid-State Lithium Batteries | (카드 없음) |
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
| `jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm` | Jiao X. et al. 2023 | Insight of electro-chemo-mechanical process inside integrated configuration of composite cathode for solid-state batteries | 모형은 약 2 GPa의 soft SE와 5 × 10−4 S cm−1의 이온 전도도를 지침으로 내놓았으나, 그 근거는 계면 불파괴 가정에 묶여 있다. |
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
| `miyahara2026_hard-carbon-particle-size-interfacial-capacitance-assb` | Miyahara et al. 2026 | The effects of carbonization temperature and particle size on the structure of hard carbon anodes for sulfide-based all-solid-state lithium-ion batteries | (카드 없음) |
