# 양극 소재 화학-기계 열화

전지 진단 · BMS · 장 `bms-cam-degrade` · 논문 13편 · 읽기 카드 13편

> Ni-rich NCM의 격자 변형과 균열, 계면상, 화학-기계 용량 감소.

## 장 서문 — Ni가 많을수록 격자는 크게 줄지만 열화 연결은 상관 수준이다

*읽기 카드 9편을 엮어 쓴 글 · 항목 31개 중 31개 검증 통과 · 2026-12-28*

층상 Ni-rich 양극에서 Ni 비율이 오르면 충전 중 격자 부피 수축이 커진다는 결과는 네 편의 측정이 같은 방향으로 받친다. 수축의 큰 몫은 깊은 충전에서 c축이 무너지면서 생긴다. [근거: Ishidzu K. et al. 2016 (`ishidzu2016_ncm-ni-fraction-lattice-volume-change-cycle-fade`); de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft`)]

그 수축이 균열과 접촉 손실을 거쳐 용량 감소로 이어진다는 연결은 대부분 조성이나 미세구조 대비의 상관이다. 균열이 무엇을 망가뜨리는지를 두고 원문끼리도 배정이 갈린다. [근거: Ishidzu K. et al. 2016 (`ishidzu2016_ncm-ni-fraction-lattice-volume-change-cycle-fade`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`); Jung S.H. et al. 2020 (`jung2020_ni-rich-compliant-microstructure-ncm-assb`); Han Y. et al. 2021 (`han2021_single-vs-polycrystalline-nca-sulfide-halide-se`)]

고체전지에서는 강성 고체전해질이 균열면에 닿지 못해 액체셀의 이득을 얻지 못한다는 해석이 서 있다. 접촉 손실과 활물질 손실을 실험으로 가른 측정은 아직 없다. [근거: Ruess R. et al. 2020 (`ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte`); Conforto et al. 2021 (`conforto2021_chemo-mechanical-ncm-active-mass-eis-psd`); Jung S.H. et al. 2020 (`jung2020_ni-rich-compliant-microstructure-ncm-assb`)]

### Ni와 격자 수축의 크기

Ni 비율이 클수록 충전 중 단위포 부피가 더 크게 줄어든다는 결과는 세 편이 같은 방향으로 냈다. de Biasi et al. 2017은 충전 중 부피 감소를 NCM111의 2.4%에서 NCM851005의 8.0%까지로 적었다. 같은 에너지에 맞춘 상한 전압에서도 수축은 Ni 함량과 함께 거의 직선으로 커졌다. Kondrakov et al. 2017의 균열 비교 논문은 4.3 V까지 첫 충전에서 NCM111 약 1.2 %, NCM811 약 5.1 %를 적었다. [근거: de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`)]

같은 조성에서도 연구실과 기준점이 달라 값을 그대로 견줄 수 없다. Ishidzu et al. 2016의 값은 같은 조성과 같은 4.5 V에서도 de Biasi et al. 2017의 격자 값보다 +0.4…+1.0 %p 크다. de Biasi et al. 2017의 8.0%는 1 h 정전압을 포함하고, Fig. 7의 0%는 원형이 아니라 넷째 충전 첫 점이다. 측정은 모두 액체 전해질과 Li 금속 상대극의 반쪽전지에서 했다. [근거: Ishidzu K. et al. 2016 (`ishidzu2016_ncm-ni-fraction-lattice-volume-change-cycle-fade`); de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft`)]

### c축 붕괴의 기구

부피 수축의 큰 몫은 Li가 절반 아래로 빠질 때 c축이 무너지면서 생긴다. Kondrakov et al. 2017의 붕괴 기구 논문은 c가 x(Li) = 0.6에서 14.469(1) Å까지 늘었다가 x(Li) = 0.25에서 13.732(2) Å로 줄고, 이 감소가 전체 부피 변화의 >70%를 차지한다고 적었다. de Biasi et al. 2017은 c축이 약 1.5% 늘었다가 모든 시료에서 다시 준다고 적었다. 검토 측이 표 S1을 다시 읽으면 여섯 조성 모두 δ 0.45에서 c가 최대다. [근거: Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft`); de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`)]

원인으로 든 O 2p에서 Ni eg로의 전하이동은 측정보다 계산에 기대고 있다. 원문은 Ni Bader 전하가 x(Li) = 0.5의 +1.47까지 오르다가 x(Li) = 0.25에서 +1.43으로 내려가는 꺾임을 산소가 니켈로 전하를 넘기는 증거로 읽었다. 검토 측은 전자 구조를 잰 Ni K와 O K 측정이 x 0.5에서 꺾이지 않는다고 본다. 계산은 Co와 Mn이 없는 LiₓNiO₂ 모형의 네 점이고, 그 가운데 x = 0.25 점은 SI 기하로 재현되지 않는다고 검토 측은 본다. [근거: Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft`)]

### 균열과 용량 감소

균열이나 격자 수축이 용량 감소를 부른다는 연결은 어느 논문에서도 대비의 상관을 넘지 못했다. Kondrakov et al. 2017의 균열 비교 논문은 50 사이클 뒤 NCM811에 입계 균열 그물이 생겼다고 적었지만, 검토 측은 사진이 상태당 한 장이고 균열 밀도와 폭이 정량되지 않았다고 본다. 이 논문의 초록은 관계를 establish한다고 적었으나 본문은 같은 연결을 가설로 적었다. Ishidzu et al. 2016은 원문 스스로 인과를 부피가 아니라 계면 부반응에 걸었다. de Biasi et al. 2017에서는 고Ni NCM의 용량 유지가 오히려 더 좋았고, 원문은 수명이 전해질 산화 같은 격자 밖 요인에도 좌우된다고 읽었다. [근거: Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`); Ishidzu K. et al. 2016 (`ishidzu2016_ncm-ni-fraction-lattice-volume-change-cycle-fade`); de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`)]

균열이 입자를 전기적으로 고립시키느냐에서 원문끼리 갈린다. Ishidzu et al. 2016은 R2가 크게 늘지 않았으므로 균열이 입자를 고립시키지 않았다고 보고, R3 증가를 전해질과의 부반응으로 해석했다. Kondrakov et al. 2017의 균열 비교 논문은 파괴가 새 반응 표면과 전기 접촉 손실로 이어진다고 서술했다. 검토 측은 Ishidzu et al. 2016의 R2도 ×2.6–3.0 올랐고 완전히 고립된 입자는 저항이 아니라 용량에서 빠진다며, 배제 추론이 약하다고 본다. [근거: Ishidzu K. et al. 2016 (`ishidzu2016_ncm-ni-fraction-lattice-volume-change-cycle-fade`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`)]

균열이 연 새 표면은 정전용량으로 읽을 수 있지만, 그 값이 늘 표면적과 맞는 것은 아니다. Oswald et al. 2020은 액체 전해액 속 NCM622 전극을 눌러 입자를 깨뜨리면 정전용량과 크립톤 흡착 표면적이 67 %와 65 %로 함께 는다고 적었다. 사이클을 돌린 전극에서는 충전 전압이 높을수록 정전용량이 더 늘었고, 부피가 거의 변하지 않는 LTO는 늘지 않았다. 그러나 303 사이클 뒤에는 활물질 몫의 정전용량이 약 3.8배, 표면적이 약 9.4배로 갈라졌다. 원문은 크립톤이 전해액보다 작은 구멍까지 들어가기 때문일 것으로 보았고, 검토 측은 어느 면적을 기준으로 삼느냐가 답을 바꾼다고 본다. [근거: Oswald et al. 2020 (`oswald2020_ncm-capacitance-vs-bet-area-cracking`)]

### 고체전지의 균열 효과

액체셀에서는 균열에 전해질이 스며 동역학을 돕지만, 고체셀에서는 그 이득이 없다. Ruess et al. 2020은 같은 NCM811 분말에서 약 3.8 V부터 액체셀의 겉보기 확산계수만 크게 올랐다고 적고, 이를 균열로 넓어진 활성 면적으로 해석했다. 검토 측은 그 정의식의 면적 지수가 Warburg 식과 맞지 않아 확산계수 비를 면적 비로 옮기면 면적 변화가 과대해진다고 본다. Jung et al. 2020에서는 액체셀에서 작던 두 양극의 차이가 Li₆PS₅Cl 고체셀에서 크게 벌어졌고, 0.5 C 200 사이클 유지율이 FCG75 79.1 %, NCA80 46.9 %였다. [근거: Ruess R. et al. 2020 (`ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte`); Jung S.H. et al. 2020 (`jung2020_ni-rich-compliant-microstructure-ncm-assb`)]

다결정과 단결정, 미세구조를 바꾼 대조는 한 요인만 바꾸지 못했다. Conforto et al. 2021에서 100 사이클 유지율은 다결정 48 %, 단결정 91 %였지만, 검토 측은 이 대조에 입도 차이와 재소성이 섞였다고 본다. Jung et al. 2020의 두 재료도 검토 측 판단으로는 BET 비표면적, 조성, 소성 온도가 함께 다르다. Han et al. 2021의 단결정·다결정과 두 고체전해질의 2 × 2 설계에서는 검토 측 계산으로 200 사이클 유지율의 교호가 −43.1 %p로 주효과보다 크다. [근거: Conforto et al. 2021 (`conforto2021_chemo-mechanical-ncm-active-mass-eis-psd`); Jung S.H. et al. 2020 (`jung2020_ni-rich-compliant-microstructure-ncm-assb`); Han Y. et al. 2021 (`han2021_single-vs-polycrystalline-nca-sulfide-halide-se`)]

### 첫 사이클 결손의 원인

고체전지의 첫 사이클 결손은 부반응보다 느린 동역학 쪽으로 해석된다. Ruess et al. 2020에서 첫 사이클 쿨롱 효율 72 %의 ASSB 반쪽전지는 정전위 방전을 더하자 약 89 %에 이르렀다. Jung et al. 2020은 70 °C 회수 방전에서 NCA80 용량이 156에서 187로 늘었다며, 낮은 첫 방전을 느린 동역학에 돌렸다. [근거: Ruess R. et al. 2020 (`ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte`); Jung S.H. et al. 2020 (`jung2020_ni-rich-compliant-microstructure-ncm-assb`)]

느린 동역학의 원인을 어디에 두느냐는 논문마다 다르다. Jung et al. 2020은 원인을 전기화학-기계 효과로 놓았지만, 검토 측은 상한을 4.1 V로 내려 부피 변형률이 같아진 조건에서도 첫 사이클 결손 차의 82 %가 남았다고 본다. Ruess et al. 2020은 ASSB의 방전 쪽 R_ct 상승을 접촉 손실이 아니라 절연 계면층 형성에 돌렸다. Han et al. 2021은 첫 사이클 쿨롱 효율이 S/LYC 87.7%, P/LPSX 72.5%로 갈렸다고 적고, LPSX의 계면 산화 분해가 부피 수축을 만든다고 해석했다. [근거: Jung S.H. et al. 2020 (`jung2020_ni-rich-compliant-microstructure-ncm-assb`); Ruess R. et al. 2020 (`ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte`); Han Y. et al. 2021 (`han2021_single-vs-polycrystalline-nca-sulfide-halide-se`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| NCM111 충전 중 단위 격자 부피 감소 | 2.4% | de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`) |
| NCM851005 충전 중 단위 격자 부피 감소 | 8.0% | de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`) |
| NCM811 단위포 부피, operando XRD | 101.38(1) to 94.26(2) Å3 | Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft`) |
| NCM811 c 최대에서 충전 끝 | 14.467(1) to 14.030(1) Å | Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`) |
| 2차 입자 부피 수축 NCM111, NCM811 | (3.3 ± 2.4) and (7.8 ± 1.5)% | Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`) |
| 첫 사이클 CE, 고체셀 NCA80 대 FCG75 | 71.2 vs 84.9% | Jung S.H. et al. 2020 (`jung2020_ni-rich-compliant-microstructure-ncm-assb`) |
| 고체셀 다결정 NCM811 100 사이클 유지율 | 48 % | Conforto et al. 2021 (`conforto2021_chemo-mechanical-ncm-active-mass-eis-psd`) |
| P/LPSX 100 사이클 뒤 균열 면적 분율 | 6.14% | Han Y. et al. 2021 (`han2021_single-vs-polycrystalline-nca-sulfide-halide-se`) |

### 아직 열린 문제

- 고체전지에서 접촉 손실과 진짜 활물질 손실을 가른 측정이 없다. Conforto et al. 2021의 활성 질량은 둘의 합이고, 원문은 이 합 전체를 접촉 손실로 불렀다. 우리 쪽에서 이 m_act(N)은 우리 적합이 내는 LAM_PE 라벨과 같은 층의 양이라 접촉 손실과 LAM_PE를 가르는 우리 물음에는 답하지 않는다. [근거: Conforto et al. 2021 (`conforto2021_chemo-mechanical-ncm-active-mass-eis-psd`)]
- Li 함량 축이 모두 통과 전하로 세어져 있어 서로 다른 논문의 격자 곡선과 계산을 같은 눈금에 놓을 근거가 없다. 검토 측 재현에서 같은 연구망의 두 NCM622 교정은 같은 격자를 x로 ≈0.067 다르게 읽는다. Kondrakov et al. 2017의 붕괴 기구 논문도 화학 분석 없이 전처리 셀 충전 첫 점을 1.00으로 두었다. [근거: de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`)]
- 균열을 수로 잰 자료가 거의 없어 균열 양과 용량 감소를 같은 축에 놓을 수 없다. Han et al. 2021의 다결정 균열 면적 분율은 첫 충전 3.93%에서 첫 방전 1.33%로 SOC에 따라 열리고 닫힌다. Oswald et al. 2020의 정전용량은 리튬을 완전히 채운 상태에서 재므로 이렇게 열렸다 닫히는 틈을 잡지 못한다. 나머지 논문의 균열은 상태당 한 시야의 정성 영상이다. [근거: Han Y. et al. 2021 (`han2021_single-vs-polycrystalline-nca-sulfide-halide-se`); Oswald et al. 2020 (`oswald2020_ncm-capacitance-vs-bet-area-cracking`); Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`); Jung S.H. et al. 2020 (`jung2020_ni-rich-compliant-microstructure-ncm-assb`)]
- c축 붕괴가 한 상의 연속 변화인지 상 분율 변화인지는 정해지지 않았다. Kondrakov et al. 2017의 붕괴 기구 논문은 전 구간을 R-3m 단상으로 정련해 이 둘을 가르지 않았다. [근거: Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft`)]

### 먼저 읽을 논문

1. de Biasi L. et al. 2017 (`debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density`) — 여섯 조성을 같은 에너지 기준으로 견준 격자 수축의 기준선이고 Li 함량 축의 가정도 드러난다.
2. Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking`) — 격자, 2차 입자, 균열을 한 쌍의 조성에서 나란히 재어 수축에서 균열로 가는 서사의 출발점이 된다.
3. Kondrakov A.O. et al. 2017 (`kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft`) — c축 붕괴의 측정과 전하이동 기구를 분리해 읽는 법을 보여 준다.
4. Ruess R. et al. 2020 (`ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte`) — 같은 분말을 액체셀과 고체셀에 넣어 균열이 두 셀에서 다르게 작동함을 보인다.
5. Conforto et al. 2021 (`conforto2021_chemo-mechanical-ncm-active-mass-eis-psd`) — 고체전지 용량 감쇠를 활성 질량과 확산 경로로 나눈 정량 시도이고 그 한계도 함께 보인다.

## 이 장의 논문 (13편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `ishidzu2016_ncm-ni-fraction-lattice-volume-change-cycle-fade` | Ishidzu K. et al. 2016 | Lattice volume change during charge/discharge reaction and cycle performance of Li[NixCoyMnz]O2 | Ni 비율이 높은 NCM은 격자 부피 변화와 초기 용량이 크고 유지율은 낮으며, 원문은 감쇠를 양극/전해질 계면 저항 증가에 돌렸다. |
| `debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density` | de Biasi L. et al. 2017 | Between Scylla and Charybdis: Balancing Among Structural Stability and Energy Density of Layered NCM Cathode Materials for Advanced Lithium-Ion Batteries | 같은 에너지를 내도록 상한 전압을 맞추면 Ni 함량이 높을수록 충전 중 격자 부피 수축이 거의 직선으로 커진다. |
| `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate` | Koerver et al. 2017 | Capacity Fade in Solid-State Batteries: Interphase Formation and Chemomechanical Processes in Nickel-Rich Layered Oxide Cathodes and Lithium Thiophosphate Solid Electrolytes | β-Li₃PS₄를 쓴 복합 양극의 유효 계면저항은 첫 충전에서 약 140 Ω 늘었고 그 증가분은 다음 방전에도 대부분 남았다. |
| `kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking` | Kondrakov A.O. et al. 2017 | Anisotropic Lattice Strain and Mechanical Degradation of High- and Low-Nickel NCM Cathode Materials for Li-Ion Batteries | NCM811은 고 SOC에서 c축이 무너져 격자와 입자가 크게 줄고 입계 균열이 많아지지만, 노화와의 연결은 상관 수준이다. |
| `kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft` | Kondrakov A.O. et al. 2017 | Charge-Transfer-Induced Lattice Collapse in Ni-Rich NCM Cathode Materials during Delithiation | NCM811의 c축 붕괴는 operando XRD로 측정됐고, 원인으로 든 O 2p에서 Ni eg로의 전하이동 시점은 DFT 네 점에 기대고 있다. |
| `koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb` | Koerver et al. 2018 | Chemo-mechanical expansion of lithium electrode materials – on the route to mechanically optimized all-solid-state batteries | 전극 재료의 부피 변화는 구속된 고체전지에 응력을 만들고, 충전 때 줄어드는 양극과 늘어나는 양극을 섞으면 그 응력 변화가 거의 사라진다. |
| `jung2020_ni-rich-compliant-microstructure-ncm-assb` | Jung S.H. et al. 2020 | Ni-Rich Layered Cathode Materials with Electrochemo-Mechanically Compliant Microstructures for All-Solid-State Li Batteries (Adv. Energy Mater. 10, 1903360) + SI | 무작위 방위의 NCA80은 첫 사이클부터 부서지고, 방사 정렬 막대 입자의 FCG75는 부피 변화를 받아내 앞선다고 원문은 적었다. |
| `oswald2020_ncm-capacitance-vs-bet-area-cracking` | Oswald et al. 2020 | Novel Method for Monitoring the Electrochemical Capacitance by In Situ Impedance Spectroscopy as Indicator for Particle Cracking of Nickel-Rich NCMs: Part I | 전극을 눌러 NCM622 입자를 깨뜨리면 정전용량과 표면적이 같은 비율로 늘지만, 303 사이클 뒤에는 활물질 몫이 약 3.8배와 약 9.4배로 갈라진다. |
| `ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte` | Ruess R. et al. 2020 | Influence of NCM Particle Cracking on Kinetics of Lithium-Ion Batteries with Liquid or Solid Electrolyte (J. Electrochem. Soc. 167, 100532) + Supporting Information | 첫 충전 중 NCM811 균열에 액체 전해질이 스며 겉보기 확산과 전하이동이 빨라지고, 강성 고체전해질 셀은 그 이득을 얻지 못한다. |
| `shi2020_assb_cathode_contact_loss_fib_sem_tomography` | Shi et al. 2020 | Characterization of mechanical degradation in an all-solid-state battery cathode | 후기에는 양극 입자 곁에서 이어진 균열이 보였고, 재가압 시험에서는 급락한 방전용량이 약 80 mAh g⁻¹까지 돌아왔다. |
| `conforto2021_chemo-mechanical-ncm-active-mass-eis-psd` | Conforto et al. 2021 | Quantification of the Impact of Chemo-Mechanical Degradation on the Performance and Cycling Stability of NCM-Based Cathodes in Solid-State Li-Ion Batteries | 다결정 NCM811의 용량 감쇠를 활성 질량 손실과 확산 경로 연장으로 나눴지만, 접촉 손실과 LAM은 가르지 못했다. |
| `han2021_single-vs-polycrystalline-nca-sulfide-halide-se` | Han Y. et al. 2021 | Single- or Poly-Crystalline Ni-Rich Layered Cathode, Sulfide or Halide Solid Electrolyte: Which Will be the Winners for All-Solid-State Batteries? | 단결정 NCA88과 Li₃YCl₆ 조합은 SE를 늘려야 가장 좋은 성능을 내고, 황화물 부반응은 다결정 NCA 분쇄를 가속한다고 원문은 적었다. |
| `liu2024_grain_level_chemomechanics_composite_cathode_degradation` | Liu et al. 2024 | Role of grain-level chemo-mechanics in composite cathode degradation of solid-state lithium batteries | 방전을 늦추면 양극 입자 안팎의 리튬 농도 차이는 줄지만, 고체전해질과 맞닿은 면의 인장응력은 사라지지 않는다. |
