# 배치 497 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-48)

대상: `zheng2022_fec_pc_na_solvation_raman_coordination` · SIB-48 (FEC/PC 섞은 1 M NaPF₆ 의 Na⁺ 용매화 · 라만 + 고전 MD · 소듐 금속 셀)
서지: Zheng, Weng, Luo, Chen, Zhang, Gu, Wang, Ye, Liu, Huang, Wu, Wang, Huang, *Deciphering the Role of Fluoroethylene Carbonate towards Highly Reversible Sodium Metal Anodes*, *Research* 2022 (2022) 9754612 · DOI 10.34133/2022/9754612

용액 분광 · 고전 MD · 소듐 금속 셀이다 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (소듐 축).

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (소듐 축).

## c — 항복·경도·크리프와 환산

이 배치에 없음 (소듐 축).

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (소듐 축).

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음 (소듐 축).

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음 (소듐 축).

## g — 2D → 3D 전이

이 배치에 없음 (소듐 축).

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음 (소듐 축).

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음 (소듐 축).

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

이 배치에 없음 (소듐 축).

## k — DEM 의 한계

이 배치에 없음 (소듐 축).

## l — 소성변형이 왜 어려운가

이 배치에 없음 (소듐 축).

## m — 받아들일 통찰

- [m] `zheng2022_fec_pc_na_solvation_raman_coordination` (Zheng et al. 2022 Research) | 섞은 용매의 껍질은 배위수가 아니라 고르는 정도 (껍질 속 두 용매의 비 ÷ 벌크의 몰 비 = 붙은 몫의 비) 로 견준다. 원문의 배위수로 되셈하면 FEC/PC 가 0.76 (부피 1:1) · 1.40 (1:4) · 1.45 (1:9) 로 [카드 산술 · PC 1.20 g/cm³ 전제] 1 을 가로지른다. 저자의 'FEC 가 PC 보다 약하게 붙는다' 는 1:1 을 두고 한 말이고, 가르기의 폭 (다음 줄) 이 1:1 도 1:4 도 1 을 걸쳐 이 자료로 굳지도 뒤집히지도 않는다 | 흐름 밖: SIB 물음 2 의 보고량 | p.4–5 · 표 S1 · 카드 §4-2
- [m] 같은 카드 | 라만의 배위수에 오차가 없으면 실린 점으로 만들 수 있다: 봉우리 자리만 묶고 폭과 높이를 풀어 원문의 맞춤만큼 맞는 가르기를 모은다. 여기서는 고르는 정도가 1:1 에서 0.6–1.3, 1:4 에서 0.9–2.6 으로 퍼지고, FEC 10 vol% 는 정해지지 않는다 [카드 산술 · 벡터 그림의 좌표] → 계산과 맞댈 점은 1:1 · 1:4 다 | 흐름 밖: SIB 물음 2 의 실험 오차 | 그림 3b (p.5) · 카드 §4-3
- [m] 같은 카드 | MD 와 실험의 배위수가 몇 % 안에서 맞아도 검증이 아닐 수 있다: 라만의 가르기 폭이 그보다 넓고, 표 S1 의 끊은 거리 · 상자의 분자 수가 없으며, 그림의 N(r) 로 낸 FEC 농도 (figure-read ≈ 2.6 · 1.7 · 1.2 · 0.9 mol/L · 판독) 가 섞은 비 (약 14 · 7 · 2.8 · 1.4) 를 안 따른다 → 분자 수 · 끝난 부피 · 끊은 거리 · 센 원자를 표에 싣고, N(r) 의 먼 쪽 기울기로 조성을 되셈해 본다 | 흐름 밖: SIB 물음 2 의 보고 방식 | 그림 3d–g · 표 S1 · 카드 §4-5
- [m] 같은 카드 | MD 에서 고른 덩어리의 LUMO 차례는 용매 수 · 알짜 전하와 섞인다: 가장 낮은 −4.72 eV 는 용매 셋짜리이고 넣은 전자가 Na⁺ 와 산소 사이에 앉으며, −4.33 eV 는 PF₆⁻ 가 들어 알짜 전하가 0 이다 (나머지는 +1). 넷짜리끼리는 FEC 가 든 쪽이 1.41 eV 낮다 (−3.55 ↔ −2.14) → 용매 수와 전하가 같은 덩어리끼리, 전자의 자리를 확인하고 견준다 | 흐름 밖: SIB 물음 1 의 덩어리 고르기 | 그림 4 (p.6) · 카드 §4-7

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 12-31 확인)

- [n] [29] T. Hou, G. Yang, N. N. Rajput et al., "The influence of FEC on the solvation structure and reduction reaction of LiPF6/EC electrolytes and its implication for solid electrolyte interphase formation," Nano Energy, vol. 64, article 103881, 2019. | m (리튬에서 껍질에 든 FEC 의 몫과 환원을 함께 본 원전 · 카드 §12)
- [n] [26] C.-C. Su, M. He, R. Amine et al., "Solvating power series of electrolyte solvents for lithium batteries," Energy & Environmental Science, vol. 12, no. 4, pp. 1249–1254, 2019. | m (두 용매를 겨루게 해 용매화 세기를 줄 세운 리튬 쪽 글 · 카드 §12)

## 카드 문제

새 카드다. 다른 카드의 틀린 곳은 찾지 못했다. 원문 문제 열두 묶음은 카드 §9 (결론이 바뀌거나 바뀔 수 있는 것 ①–⑤ · 값을 옮길 때 조심 ⑥–⑩ · 오타 수준 ⑪–⑫).
