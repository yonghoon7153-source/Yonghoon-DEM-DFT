# batch 340 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-24 · N-256)

대상: `liang2026_stacking_pressure_anode_free_ssb_three_electrode_interface_fem` · N-256 (1저자 12-24 업로드) · 본문 11 쪽 + SI 11 쪽 (그림 S1–S17 · 표 S1) + 데이터 XLSX 2
서지: Jianneng Liang, Matthias Bohnen, Ralf Müller, Robert Leiter, Simon Fleischmann, Shuya Gong, Mervyn Rohit Soans, Stefano Passerini, Alberto Varzi, *Stacking Pressure-Driven Interfacial Dynamics in Anode-Free Solid-State Lithium Batteries*, *Advanced Science* 2026, 0, e76888 · DOI 10.1002/advs.76888

무음극 Ni | Li₆PS₅Cl | NMC811 셀의 적층 압력 실험 (3 전극 셀) + 축대칭 선형 탄성 FEM — DEM 0 · MPM 0. 쪽 = PDF 쪽 (인쇄 쪽 'n of 11' 과 같다).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (LPSC 펠릿 80 MPa → 셀째 370 MPa · 두께 · 밀도 · 기공률 미기재 · 카드 §3b)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (370 MPa 에서 운전압으로 낮추지만 되돌아오는 양을 재지 않음 · 카드 §3b)

## c — 항복·경도·크리프와 환산

- [c] `liang2026_stacking_pressure_anode_free_ssb_three_electrode_interface_fem` | Li 항복 0.57–1.26 MPa (ref 44 = Fincher 2020 을 인용 · 측정 아님) · FEM 입력 E · ν: Li 7.82 GPa · 0.381 / Ni 190 · 0.305 / Li₆PS₅Cl 21 · 0.28 | 본문 p.9 · SI `Table S1` · 카드 §6 | [본문] | `Table S1` 출처 없음 (SI 에 참고문헌 목록 없음) — 물성값으로 옮기지 않는다 · 일축 항복 세기 환산 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음 (FEM 격자 · 요소 수 미기재 · 카드 §6)

## g — 2D → 3D 경고·증거

- [g] `liang2026_stacking_pressure_anode_free_ssb_three_electrode_interface_fem` | FEM 은 Li 섬 하나를 축대칭으로 둔 회전체 (영역 반지름 ≈83 · ≈250 µm [판독]) — 실물 섬은 서로 합쳐지는 여러 개 (`Fig. S13`). 저자는 섬 사이 상호 작용 · 3D 배열로 옮길 때의 차이를 말하지 않는다 | 카드 §6 · `Fig. 5` · `Fig. S13` | [본문] · [판독] | 섬 크기를 SEM 에서 입력

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음 (NMC811@LNO : LPSC : C65 : VGCF = 70 : 27.5 : 1 : 1.5 wt% · 370 MPa 만 · 기공률 없음 · 본문 p.8)

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `liang2026_stacking_pressure_anode_free_ssb_three_electrode_interface_fem` | 운전 중 셀 압력 변화를 재지 않음 (걸어 준 값만) · 크리프 측정 없음 · FEM 은 확산 방정식 없이 스냅숏이고 f 는 시간이 아니다 (저자 인정) | 본문 p.9 `txt_p9_model_limitations` · 카드 §15 | [본문] | —

## k — DEM의 한계

- [k] 같은 카드 (Liang et al., 2026, *Adv. Sci.*) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] 같은 카드 (Liang et al., 2026, *Adv. Sci.*) | 걸어 준 응력이 Li 항복 (0.57–1.26 MPa) 을 넘어 Li 소성을 넣어야 하는데, 실제 소성 이력을 모르므로 Li 섬에 대각합 0 고유 변형률 diag(0.5f, 0.5f, −f) 를 f = 0–20 % 로 바꿔 넣은 선형 탄성 계산으로 우회. 원문: "As we do not know the true plastic history of the Li island, different assumptions of the eigenstrain are presented" · 결론은 σzz 거의 불변 · σ₀ 모양 유지 → "the predicted diffusion can be considered independent of plastic deformation". 맞춘 값 0 개 (모두 가정) · 검증 없음 · 비용 미기재 | 본문 p.8–9 · `eq_p9_constitutive_eigenstrain` · `eq_p9_eigenstrain_tensor` · `txt_p8_eigenstrain_diffusion_independent` · 카드 §6 | [본문] | Li 크리프 흐름은 모델에 없다 · '소성과 무관' 은 고정 변형률을 바꾼 민감도이지 흐름을 푼 결과가 아니다

## m — 받아들일 통찰

- [m] 같은 카드 | 압력 효과를 계면별로 견줄 때 상대 비율만 쓰면 작은 값 쪽이 늘 '더 좋아진' 것처럼 보인다 — 이 논문은 양극 −56.2 Ω (31.6 %) · 음극 −16.6 Ω (91.7 %) 로 절댓값은 양극이 더 큼 [카드 산술] → 상대 · 절대 Ω·cm² 를 함께 보고 | 흐름 밖: 계면 저항 보고 방식 | 본문 p.3 · 카드 §5b
- [m] 같은 카드 | 양극 · 음극 분극은 mV 로 견주되 기준 (같은 용량 · 같은 분율) 을 둘 다 적는다 — 전위 자체 (≈3.8 V) 를 분모로 한 '양극 변화 < 2 %' 는 공식 데이터로 같은 충전 용량에서 28–85 mV (음극 22–25 mV) 이지만 같은 분율로 보면 순서가 뒤집힌다 [데이터] | 흐름 밖: 3 전극 셀 해석 | 본문 p.4 `Fig. 1` g · 카드 §5c
- [m] 같은 카드 | 압력 결론을 낼 셀 쌍의 R_SSE 부터 확인 — 이 셀 쌍은 RE 기준 음극 고주파 절편 149.6 ↔ 42.1 Ω (3.6 배) [데이터] 로 비교 대상 계면 차보다 크다 | 흐름 밖: 실험과의 대조 · 반복 셀 | 카드 §5d
- [m] 같은 카드 | 제작압 (370 MPa · 1 분) 과 운전 적층압 (0–20 MPa) 을 따로 적는 보고 꼴 | 단계 0 (판정 기준을 결과 전에 적는 일 — 압력 조건 명시) | 본문 p.2 · p.8 · `txt_p2_370mpa_then_stack_pressure`

## n — 논문 에이전트 후보

- [n] E. Kazyak, M. J. Wang, K. Lee, et al., "Understanding the Electro-Chemo-Mechanics of Li Plating in Anode-Free Solid-State Batteries With Operando 3D Microscopy," Matter 5 (2022): 3912 (서지 일부만 · DOI 없음) | j · m — 무음극 Li 물집 성장과 압력 · 집전체 강성 · 점착의 모델 (원문 p.2 ref 22) | litdb 확인: `kazyak2020_li_penetration_ceramic_se_operando_microscopy` 만 있음 (다른 논문) → 없음
- [n] C. Lee, J. Y. Kim, K. Y. Bae, et al., "Enhancing Electrochemomechanics: How Stack Pressure Regulation Affects All-Solid-State Batteries," Energy Storage Materials 66 (2024): 103196 | m — 적층 압력 조절의 전기화학 영향 (ref 16) | litdb 확인: DOI · 제목 낱말 grep 없음
- [n] C. Wang, T. Deng, X. Fan, et al., "Identifying Soft Breakdown in All-Solid-State Lithium Battery," Joule 6, no. 8 (2022): 1770–1781 | j — 이 논문의 20 MPa '연한 단락' 판정 근거 (ref 23) | litdb 확인: 없음
- [n] C. Lee, S. Y. Han, J. A. Lewis, et al., "Stack Pressure Measurements to Probe the Evolution of the Lithium–Solid-State Electrolyte Interface," ACS Energy Letters 6, no. 9 (2021): 3261–3269 | b · j — 운전 중 셀 압력 변화 측정 (이 논문에 없는 것) (ref 19) | litdb 확인: 없음
- [n] C. D. Fincher, D. Ojeda, Y. Zhang, G. M. Pharr, and M. Pharr, "Mechanical Properties of Metallic Lithium: From Nano to Bulk Scales," Acta Materialia 186 (2020): 215–222 | c · l — FEM 의 Li 항복 출처 (ref 44) | litdb 확인: 카드 없음 · `wishlist.md` 에 이미 있음 (12-23 듀엣)

## 카드 문제

없음 (원문 문제 19 건 (§8 의 22 줄 중 3 · 17 · 19 번은 문제 아님) 은 카드 §8 에 원문 쪽의 것으로 적었다)
