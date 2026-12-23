# batch 332 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-23 · N-248)

대상: `qu2026_chi0_empirical_scaling_laws_graph_free_mlip` · N-248 (1저자 12-23 업로드 · SE·DFT 축 범용 MLIP) · 33 쪽 전문 (본문 13 · 참고문헌 216 · 부록 A–C · 표 I–IX) · 따로 온 SI 없음
서지: Eric Qu, Tobias Kreiman, Kelvin Lee, Atul Thakur, Yutong Bai, Aditi S. Krishnapriyan, "χ0: Empirical Laws Guide Atomistic Modeling at Scale", arXiv:2612.35451v1 [cs.LG] (2026-12-21) · DOI 없음 · 33 쪽 (그림 12 · 표 9 · 부록 A–C 포함) · 프리프린트 미심사

## a — 순수 SE의 압력별 기공 곡선

해당 없음 — 원자 단위 퍼텐셜 논문이라 입자 · 압력 · 기공을 다루지 않는다

## b — 탈압 때 되돌아오는 양과 측정법

해당 없음 — 원자 단위 퍼텐셜 논문이라 입자 · 압력 · 기공을 다루지 않는다

## c — 항복·경도·크리프와 환산

해당 없음 — 탄성 (K · G) 의 실험 대비 중앙값 오차만 있다 (Teacher 2.68 · 2.14 GPa · 카드 §4-2 · Table IV · [본문]). 항복 · 경도 · 크리프는 없고 황화물 값도 없다.

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

해당 없음 — 원자 단위 퍼텐셜 논문이라 입자 · 압력 · 기공을 다루지 않는다

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

해당 없음 — 원자 단위 퍼텐셜 논문이라 입자 · 압력 · 기공을 다루지 않는다

## f — MPM 접촉·강체 결합·해상도

해당 없음 — 원자 단위 퍼텐셜 논문이라 입자 · 압력 · 기공을 다루지 않는다

## g — 2D → 3D 경고·증거

해당 없음 — 계산이 전부 3D 원자 셀이다

## h — DEM → FE · MPM 넘김 선례

해당 없음 — 원자 단위 퍼텐셜 논문이라 입자 · 압력 · 기공을 다루지 않는다

## i — 복합양극의 압력별 기공

해당 없음 — 원자 단위 퍼텐셜 논문이라 입자 · 압력 · 기공을 다루지 않는다

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

해당 없음 — 저자가 적은 한계는 무기 벌크 자료 부족 · 실험과의 큰 오차 · 10 억 원자 시연의 검증 부족이다 (p.5 · p.6 · p.13). 가압과 닿지 않는다

## k — DEM의 한계

- [k] `qu2026_chi0_empirical_scaling_laws_graph_free_mlip` (Qu, Kreiman, Lee, Thakur, Bai, Krishnapriyan, 2026, arXiv:2612.35451v1) | **말 없음** (DEM 을 쓰지도 언급하지도 않는다) | — | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] `qu2026_chi0_empirical_scaling_laws_graph_free_mlip` (Qu, Kreiman, Lee, Thakur, Bai, Krishnapriyan, 2026, arXiv:2612.35451v1) | **말 없음** (입자 변형 계산 0) | — | [본문] | —

## m — 받아들일 통찰

- [m] `qu2026_chi0_empirical_scaling_laws_graph_free_mlip` (Qu, Kreiman, Lee, Thakur, Bai, Krishnapriyan, 2026, arXiv:2612.35451v1) | 속도 · 정확도 그림을 읽을 때 정밀도 모드 · 주기성 · 회전 횟수를 같이 묻는다: 이 논문의 OMol25 정확도는 여덟 회전의 예측인데 (p.26 · 평균이라는 말은 없음) 속도 쪽에는 그 말이 없고, 크기별 속도는 비주기 물방울에서 쟀다 · 흐름 밖: MLIP 고르기 표 | 카드 §4-7 · §10-1 · `Fig. 1` · `Fig. 11b` · p.26 | [본문] · [카드 해석] | 한 번 계산의 오차는 원문에 없음
- [m] 같은 카드 | 등변이 아닌 모델에는 '회전 시험' 이 필수 단위 시험이다: 같은 계산량에서 모델이 클수록 회전 코사인이 낮고 (0.9947 → 0.9858), 저자는 결정 평가에서 힘 · 응력을 점군으로 평균해 메운다. 무질서 셀은 점군이 낮아 그 도움이 작다 · 흐름 밖: MLIP committee 입장 시험 | 카드 §9 · §11-2 · `Fig. 10c` · p.26 | [판독] · [본문] · [카드 해석] | 직접 힘 사전학습 모델의 값 · 완성 모델 값 없음
- [m] 같은 카드 | 라벨의 이론 수준이 다른 자료를 섞을 때 해석식 분산을 빼고 배운 뒤 추론 때 더하면 헤드를 나눠 쓸 수 있다 · 새 이론 수준은 원래 가중치를 얼리고 LoRA rank 16 + 새 헤드로 얹는다 · 흐름 밖: 미세조정 설계 | 카드 §5-2 · §5-4 · Table VII · p.29 | [본문] | 비용 '한 시간' 의 GPU 수 없음

## n — 논문 에이전트 후보

- [n] R. Liu, A. C. Thakur, M. K. Phuthi, S. Koo, J. Qi, T. W. Ko, A. S. Rosen, and S. P. Ong, Matcalc: A workflow harness for materials property calculation and benchmarking (2026), arXiv:2611.40407 (ref 54) | 무기 고체 MLIP 를 실험값과 견주는 벤치마크 정의 — 가압 질문 a–l 에는 안 닿음 · m (MLIP 고르기) | litdb 확인: papers/ 에 MatCalc · 2611.40407 없음
- [n] L. Barroso-Luque et al., Open materials 2024 (omat24) inorganic materials dataset and models (2024), arXiv:2410.12771 (ref 66) | UMA `omat` 과 χ0 PBE 헤드의 공통 학습 자료 — 황화물이 얼마나 들었는지 확인할 원전 · m | litdb 확인: 자기 카드 없음 (mehdizadeh2025 가 번호만 인용)
- [n] S. Mannan et al., Uniffbench: Evaluating universal machine learning force fields against experimental measurements (2026), arXiv:2508.05762 (ref 59) | 계산 벤치마크 점수와 실험 일치가 갈리는 근거 · m | litdb 확인: papers/ 에 없음

## 카드 문제

- 원문 쪽 (카드 §10 에 적음): OMol25 정확도 (여덟 회전의 예측 · p.26) 와 속도의 조건 차 [카드 해석] · q·k 곱 '남긴 여섯' (p.12) ↔ 셋 (`Fig. 11d`) · 백금/금 (p.6) ↔ Ru(0001) (`Fig. 12a`) · 표적 예산 3 × 10²² (`Fig. 10b`) ↔ 1.2 × 10²² (Table VIII) (자릿수는 같음) · 벤치마크 95 (p.24) ↔ 152 줄 (Table IX) · OMC25 D3(BJ) (p.4) ↔ D3(0) (Table VII) · 작은 모델 'more accurate' ↔ Table V · Teacher 의 D4 밀도가 S · UMA 보다 나쁨.
- 다른 카드: `uma2026_family_of_universal_models_for_atoms` 에 UMA-S-1.2.1 · Nitro 모드가 없다. OMat24 검증값 (UMA-S = 1.1 구조 · 11.3 meV/atom · 57.1 meV/Å) 은 이 논문이 잰 UMA-S-1.2.1 (16.86 · 62.3) 과 모델 · 분할이 달라 견주지 않는다. 고치지 않았다.
