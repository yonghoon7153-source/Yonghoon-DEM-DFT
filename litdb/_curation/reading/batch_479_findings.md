# 배치 479 정독 근거 (한 편 · 2026-12-31 · 소듐 이온전지 축 SIB-30)

대상: `schuster2026_vc_fec_sei_stability_dissolution_sib` · SIB-30 (VC · FEC 로 만든 SEI 의 안정성과 녹음)
서지: Schuster, Hu, King, Lapidus, Hall, Nyholm, Younesi (교신 Schuster · Younesi), *Understanding the stability of the solid electrolyte interphase formed by vinylene carbonate and fluoroethylene carbonate in sodium-ion batteries*, *Faraday Discuss.* 269 (2026) 268–281 · DOI 10.1039/d6fd00038j

모형 셀의 전기화학과 XPS · GC-MS 실험이다 — DEM 0 · MPM 0 · 가압 0. 질문 a–l 은 이 배치에 없다 (소듐 축).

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

- [m] `schuster2026_vc_fec_sei_stability_dissolution_sib` (Schuster et al. 2026 Faraday Discuss.) | NaF 3.057 · Na₂CO₃ 3.648 mg/L (EC:DEC) 는 이 논문이 잰 것이 아니라 Ma 2021 의 값을 옮긴 것이다. 이 논문이 잰 것은 쉬기 앞뒤의 환원 전하뿐이다. 유기 성분의 용해도는 어디에도 없고, 용액에서 본 이름 모를 봉우리에 저자가 든 후보는 diethyl-2,5-dioxahexane dicarboxylate 하나다 (SI p.2 · 전극 쪽에서는 C 1s 약 291 eV 의 아주 약한 봉우리를 poly-VC 로 배정) → 녹는 자유 에너지를 맞출 값은 원전에서 가져오고, 유기 산물은 무기 염과의 차로 싣는다 | 흐름 밖: SIB 물음 4 | p.11 · 카드 §4-1
- [m] 같은 카드 | '첨가제 SEI 가 더 녹는다' 는 초록에만 있다 ("due to higher solubility"). 본문은 "dissolved … or detached" 이고 (p.5) 첨가제 셀의 까닭으로는 첨가제가 막지 못하는 에톡사이드 반응을 든다 (p.10 · 문헌 27). 첨가제 셀에서 더 든 전하는 주로 0.6–1.5 V (VC · FEC 가 환원되는 자리) 에 있다 (공개 자료 · 구간은 카드가 정함) → 다시 든 전하를 녹은 양으로 바꾸지 않는다. FEC 셀의 XPS 와 GC-MS 는 없다 | 흐름 밖: SIB 물음 4 의 근거 고르기 | p.1 · p.5 · p.10 · 카드 §4-5 · §5-1
- [m] 같은 카드 | 쉼의 몫은 쉼 앞의 시험이 몇 시간짜리였나에 따라 갈린다: FEC ÷ 첨가제 없음이 10 h 짜리 CV 사이클끼리는 1.1 (쉬지 않은 셀의 줄어듦을 빼면 1.7), 몇 분짜리 정전류 사이클 뒤에는 14 다 (공개 자료 · 카드 산술) → 저장 시험의 문헌값은 앞 시험의 길이와 함께 옮긴다. 방향 (첨가제 셀이 더 든다) 은 평균으로 VC 의 세 셈과 FEC 의 두 셈에서 서지만, CV 의 3째 − 2째로 잰 FEC 는 첨가제 없는 셀과 갈리지 않는다 (평균 0.35 ↔ 0.31 · 가운데값 0.28 ↔ 0.30 µAh/cm²) | 흐름 밖: 저장 시험 읽는 법 | 그림 2 · 4 · 5 · 카드 §4-4
- [m] 같은 카드 | 환원 차례의 실험 점검: 봉우리 전류의 반에 이르는 전위가 VC 1.08–1.23 V (다섯 셀) 로 FEC 0.97–0.99 V (네 셀) 보다 높다 (2 wt% · 0.1 mV/s · 비가역 · 기준 3.3 V 로 둠). 시작 전위도 열역학 전위도 아니고 VC 셀끼리 봉우리가 0.2 V 갈린다 → 계산은 재는 끝마다의 차례를 내고 부호만 맞댄다 | 흐름 밖: SIB 물음 1 | 그림 2 · 5 · S2 · 카드 §4-6
- [m] 같은 카드 | Na 금속 상대 셀에서는 2 wt% VC 의 봉우리가 사라지고 셀끼리의 퍼짐이 커진다 (10 wt% 면 다시 보임). 저자는 Na 가 VC 를 일부 먼저 쓴 탓으로 읽는다 (p.11 은 가정, p.7 · SI p.3 은 단정 · 씻은 용액의 VC 농도는 "similar" · SI p.2) → 반쪽 셀의 첨가제 자료를 대조로 쓸 때 상대 전극을 함께 적는다 | 흐름 밖: 대조 실험 고르기 | p.6–7 · p.11 · SI p.2–3 · 그림 3 · S3

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 · wishlist · 받을 목록 47 편 12-31 확인)

- [n] (27) J. Hu, H. Wang, F. Yuan, J. Wang, H. Zhang, R. Zhao, Y. Wu, F. Kang and D. Zhai, Nano Lett., 2024, 24, 1673–1678. | m (에톡사이드가 EC · DEC 를 이어 공격하는 기전 · 녹는 유기 산물의 후보)
- [n] (18) J. Timhagen, V. Thangavel, J. Forero-Saboya, J. Weidow and P. Johansson, Electrochim. Acta, 2025, 539, 147051. | m (NaF · Na₂CO₃ 가 더 녹는다는 인용)
- [n] (15) N. Xin, Y. Sun, M. He, C. J. Radke and J. M. Prausnitz, Fluid Phase Equilib., 2018, 461, 1–7. | m (같은 문장의 인용 · 어느 염인지 확인할 것)
- [n] (20) L. A. Ma, A. Buckel, A. Hofmann, L. Nyholm and R. Younesi, Adv. Sci., 2024, 11, 2306771. | m (탄소 입힌 Al 모형 셀의 앞 논문)
- [n] (4) J. Fondard, E. Irisarri, C. Courrèges, M. R. Palacin, A. Ponrouch and R. Dedryvère, J. Electrochem. Soc., 2020, 167, 070526. | m (C 1s 배정 · FEC 와 VC 의 온전지 자료)

## 카드 문제

새 카드다. 원문 문제 여덟 묶음은 카드 §9 (결론을 좁혀 읽을 것 ①–④ · 값을 옮길 때 조심 ⑤–⑦ · 오타 수준 ⑧). 다른 카드에서 본 것 하나: `mogensen2016_sei_solubility_na_vs_li_self_discharge` §7-1 이 이 논문의 셈을 100 mL · mAh 로 옮겼는데 쪽 그림의 단위는 100 µL · µAh 다. 비가 같아 그 줄의 결론은 안 바뀐다.
