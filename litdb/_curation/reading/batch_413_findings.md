# 배치 413 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-329)

카드 = `randau2021_carbon_additive_morphology_vgcf_alumina_coated_microwire_composite_cathode` (원문 = 본문 14 쪽 (인쇄 p.1380–1393) + SI 16 쪽 · 크롭 49 = 그림 19 + 표 8 + 식 2 + 근거 문단 20 · 판독 원자료 209 행).
서지 (k · l 인용용) = Randau S., Walther F., Neumann A., Schneider Y., Negi R. S., Mogwitz B., Sann J., Becker-Steinberger K., Danner T., Hein S., Latz A., Richter F. H., Janek J., *On the Additive Microstructure in Composite Cathodes and Alumina-Coated Carbon Microwires for Improved All-Solid-State Batteries*, Chem. Mater. 33 (2021) 1380–1393, DOI 10.1021/acs.chemmater.0c04454.
재료 = NCM622 + β-Li₃PS₄ + 탄소 네 가지.  LPSCl 은 없다.  SVF = 전극 전체에 견준 부피 몫 · tau2 = tortuosity factor (√ 를 씌우지 않은 값).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (β-Li₃PS₄ 분리막 60 mg · 지름 10 mm · 425 µm 라는 값만 있고 기공 · 진밀도는 없다).

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (단단한 NCM 이 둘레 VGCF 에 큰 힘을 준다는 말뿐 p.1389).

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음 (복셀은 전극 1 µm · 탄소 조각 31.25 nm = 섬유 지름의 약 1/3 · 수렴 점검은 적혀 있지 않음).

## g — 2D → 3D
이 배치에 없음 (모두 3D).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음 (약 380 MPa 성형 하나 · 기공을 재지 않음 · 계산은 활물질 45 % 와 나머지를 채운 섞인 상으로 셈).

## j — 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] randau2021_carbon_additive_morphology_vgcf_alumina_coated_microwire_composite_cathode | 방전 모델은 SE 박리와 고르지 않은 입자 분포를 넣지 않고 집전체와의 완전한 접촉을 둔다 | 카드 §3-3 · p.1388 | [본문] | 압력 이야기는 아님

## k — DEM 의 한계
- [k] randau2021_carbon_additive_morphology_vgcf_alumina_coated_microwire_composite_cathode | **말 없음** (DEM 을 쓰지 않는다) | 카드 §9 | — | —

## l — 소성변형이 왜 어려운가
- [l] randau2021_carbon_additive_morphology_vgcf_alumina_coated_microwire_composite_cathode | **말 없음** (SE 는 빈 곳을 채운 상으로 두고 변형을 풀지 않는다) | 카드 §9 | — | —

## m — 받아들일 통찰
- [m] randau2021_carbon_additive_morphology_vgcf_alumina_coated_microwire_composite_cathode | **이어짐과 쓰임을 가른다**: 무탄소 전극의 고립 활물질은 5 % (SI 의 칸 이름대로 전극 부피 몫이면 활물질의 11 %) 인데 계산 용량은 VGCF 전극보다 27 % 적다 (구조 하나씩의 계산 · 난수를 바꾸면 고립 몫 3.6–9.0 %).  이어져 있어도 다 쓰이지 않는다.  단계 7 | Table S4 · Fig. 6a · 6b (카드 §4-4) | [본문 + 판독 + 카드 산술] | 고립 몫의 분모가 본문과 SI 에서 다름
- [m] 같은 카드 | **도전재 스윕은 망의 유효 전도도만으로 읽지 않는다**: 계산한 유효 전도도는 0.5 → 6 mg 에서 67 배 뛰지만, 실험의 첫 방전은 1 wt% 까지 1 wt% 마다 약 22, 그 뒤 4–5 mAh/g 씩만 는다.  단계 7 | Table S5 · Fig. 5d (카드 §4-1) | [본문 + 판독] | 함량마다 곡선 하나 · 반복 수 적혀 있지 않음
- [m] 같은 카드 | **같은 조성의 난수 다섯에서 용량이 100–121 mAh/g 로 갈렸다**: 첨가제의 이득이 이 폭보다 작으면 구조 하나로 말하지 않는다.  단계 7 | Table S4 (카드 §2-5) | [본문] | 구 무작위 채움 · 45 vol%
- [m] 같은 카드 | **함정 — 표의 단위**: SI 의 "유효 전도도 S/cm" 는 벌크에 견준 비로 읽어야 그림과 맞는다 (× 83).  계산값을 견줄 때 그림의 축으로 한 번 되살린다.  단계 7 | Table S5 ↔ Fig. 2a (카드 §2-4) | [카드 산술] | Table S4 는 어느 쪽인지 [미확인]

## n — 논문 에이전트 후보
- [n] Hein, S.; Danner, T.; Westhoff, D.; Prifling, B.; Scurtu, R.; Kremer, L.; Hoffmann, A.; Hilger, A.; Osenberg, M.; Manke, I.; Wohlfahrt-Mehrens, M.; Schmidt, V.; Latz, A. Influence of Conductive Additives and Binder on the Impedance of Lithium-Ion Battery Electrodes: Effect of Morphology. J. Electrochem. Soc. 2020, 167 (1), 013546. (SI 참고 8 그대로) | m · 단계 7 — 첨가제를 섞인 상으로 셀 계산에 넣는 앞 예 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음
- [n] Deng, S.; Sun, Y.; Li, X.; Ren, Z.; Liang, J.; Doyle-Davis, K.; Liang, J.; Li, W.; Norouzi Banis, M.; Sun, Q.; Li, R.; Hu, Y.; Huang, H.; Zhang, L.; Lu, S.; Luo, J.; Sun, X. Eliminating the Detrimental Effects of Conductive Agents in Sulfide-Based Solid-State Batteries. ACS Energy Lett. 2020, 5, 1243−1251. (참고 37 그대로) | m · 흐름 밖: 도전재 — 탄소 겉에 전도성 고분자를 입히는 다른 길 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음
- [n] Usiskin, R. E.; Maier, J. Guidelines for Optimizing the Architecture of Battery Insertion Electrodes Based on the Concept of Wiring Lengths. Phys. Chem. Chem. Phys. 2018, 20, 16449−16462. (참고 43 그대로) | m · 단계 7 — 활물질까지의 배선 길이로 전극을 고르는 법 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §12 에 무게별로 적었다 (결론을 읽을 때 조심 3 · 값을 옮길 때 조심 4 · 오타 · 작은 어긋남 6).
- `schubert2026_pressure_dependence_charge_transport_ncm82_lpscl_composite_cathode` 659 줄 · `zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane` §12 · `_curation/wishlist.md` 570 줄의 "카드 없음" 은 이제 낡았다.
- `walther2020_carbon_additive_decomposition_thiophosphate_cathode` (같은 그룹 · 같은 배합): 틀린 곳은 아니다.  그 카드의 감소 속도 (무탄소 100 사이클 약 92 % [그 카드 판독]) 와 이 논문 (50 사이클 46 % [판독]) 이 크게 달라, 한쪽 유지율만 옮기지 않는다.
