# batch 338 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-23 · N-254)

대상: `yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer` · N-254 (1저자 12-23 업로드) · 본문 10 쪽 + SI 34 쪽 (그림 S1–S25 · 표 S1 · S2)
서지: Ziwei Yuan, Jiangbin Yu, Xiaoyan Li, Junxiong Wu et al., *Mastering interfacial stability in all-solid-state batteries via flux-matching between lithium deposition and creep rate*, *Energy Storage Materials* 2026, 92, 105633 · DOI 10.1016/j.ensm.2026.105633

Li 음극 쪽 중간층 논문 (실험 + 2D 위상장 FEM + DFT NEB) — DEM 0 · MPM 0. 쪽 = PDF 쪽 (본문은 인쇄 쪽과 같다).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (Li₆PS₅Cl 150 MPa 한 값 · 두께와 밀도 미기재 · SI p.2)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

- [c] `yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer` | Li 의 Coble 식 ε̇ = 50 D_gb b⁴ σ_e/(k_B T d³) 과 전위 크리프 식 ε̇ = (D b/k_B T) σ_ref (σ_e/σ_ref)ⁿ · 입력 D_gb 1 × 10⁻¹⁵ · D 1 × 10⁻¹⁷ m²/s · b 4 × 10⁻¹⁰ m · d 50 nm · n 4 · E 7.8 GPa · ν 0.34 (333 K) | SI p.5–6 · `eq_9` · `eq_10` · `Table S1` · 카드 §5 · §6a | [본문] | **측정이 아니라 모사 입력** · 출처 없음 · σ_ref 미기재 — 물성값으로 옮기지 않는다 · Li 이고 SE 가 아니다
- [c] `yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer` | SE 입력 E 20 GPa · ν 0.3 | `Table S1` | [본문] | 출처 없음 · 측정 아님

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

- [g] `yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer` | 층의 기공 분포가 단면 SEM 이진화의 2D 넓이 (합 ≈4.6 / 7.15 %) 이고, FEM 도 2D 에 0.332 µm 층 (실물 ≈2 µm) 이다. 저자는 3D 로 옮길 때의 차이를 말하지 않는다 | `Fig. S8` · `Fig. 1` 캡션 | [판독] · [본문] | 사진 한 장씩 · 문턱값 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음 (NCM811 : SE : VGCF 60 : 35 : 5 · 200 MPa 만 있고 기공률 없음 · SI p.2)

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

이 배치에 없음 (원문이 한계를 적지 않는다)

## k — DEM의 한계

- [k] 같은 카드 (Yuan et al., 2026, *Energy Storage Mater.*) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] 같은 카드 | Li 의 흐름을 크기에 따라 다른 법칙 (작은 기공 = Coble · 큰 기공 = 전위 크리프) 으로 나눠 풀었고, 전환을 계산하지 않고 층마다 손으로 정했다. 층의 이온 전도도도 6 배 다르게 넣어 (`Table S1`) 차이를 크리프 하나로 돌릴 수 없다 | SI p.5 · `txt_s5_coble_assigned` · `txt_s5_dislocation_assigned` | [본문] · [카드 해석] | SE 소성이 아니라 Li 크리프다

## m — 받아들일 통찰

- [m] 같은 카드 | 쌓는 속도와 흐르는 속도의 비 (K) 를 한 줄로 어림하면 압력 · 틈 · 전류의 자릿수를 견줄 수 있다. 단 σ · φ · 흐름 길이를 함께 적어야 하고, 이 논문의 입력에 응력을 적층압으로 놓으면 (원문에 없는 가정) 결론 (K > 1) 이 나오지 않는다 (0.05–0.6). 반대로 park2025 카드의 되셈 확산 값을 넣으면 2 mA/cm² 에서 ≈35–42 로 뒤집힌다 (카드 §9) · 흐름 밖: Li 음극을 넣는 연속체 계산 | `eq_K_flux_ratio` · 카드 §5 | [본문] · [카드 산술] | 문턱 1 은 자릿수로만
- [m] 같은 카드 | 기전을 모형에 손으로 넣으면 모사는 그 기전의 증거가 되지 못한다 — 적지 않은 σ_ref 하나가 어느 층이 빠른지를 뒤집는다 (≈37 MPa 아래면 전위 크리프가 더 빠름) | `eq_10` · 카드 §6a | [카드 산술] | σ_e = 5 MPa · d 50 nm 에서의 셈
- [m] 같은 카드 | 층의 이온 전도도로 셀 안 저항을 셈하면 잰 분극과 안 맞는다 (93 ↔ 12.5–15.5 mV) — 운전 중 이온이 환원되는 자리가 다르거나 차단 셀의 σ_i 가 낮게 나왔을 수 있어, 그 값을 셀 저항에 그대로 쓰지 못한다 · 흐름 밖: 수송 모형의 입력 고르기 | p.4 · p.6 · 카드 §10-7 | [본문] · [카드 산술] | 층 두께 2 µm 로 셈

## n — 논문 에이전트 후보

- [n] Y. Chen, Z. Wang, X. Li, X. Yao, C. Wang, Y. Li, W. Xue, D. Yu, S.Y. Kim, F. Yang, A. Kushima, G. Zhang, H. Huang, N. Wu, Y.-W. Mai, J.B. Goodenough, J. Li, Li metal deposition and stripping in a solid-state battery via Coble creep, Nature 578 (2020) 251–255 | 작은 관 속 Li 의 Coble 크리프 원전 (c · m) | 참고 38 | 카드 없음
- [n] W.S. LePage, Y. Chen, E. Kazyak, K.-H. Chen, A.J. Sanchez, A. Poli, E.M. Arruda, M.D. Thouless, N.P. Dasgupta, Lithium mechanics: roles of strain rate and temperature and implications for lithium metal batteries, J. Electrochem. Soc. 166 (2019) A89–A97 | 온도와 속도에 따른 Li 멱법칙 크리프 측정 (c) | 참고 41 | 카드 없음
- [n] C.D. Fincher, D. Ojeda, Y. Zhang, G.M. Pharr, M. Pharr, Mechanical properties of metallic lithium: from nano to bulk scales, Acta Materialia 186 (2020) 215–222 | 크기에 따른 Li 강도 측정 (c) | 참고 37 | 카드 없음

## 카드 문제

- 원문 안의 어긋남 (카드 §10): K 숫자 없이 K > 1 결론 · 응력을 파괴 인성과 견줌 · `Fig. S1` 색 막대 10⁻⁶ N/m² · 'Molar volume' 6.94 g/mol · `Fig. 2` k 의 Li 자리 (탄소 띠 아래) ↔ 본문 ('SSE/LBCMI interface') · 단락 636 ↔ ≈646 h · 2C 400 회 95.69 ↔ ≈91 mAh/g · `Fig. 3` i 의 이름표 ↔ `Table S2` (밀려 있음) · `Fig. S18` 캡션의 그림 번호.
- `park2025_…` 와 글자가 다르다: 저쪽 θ = 이쪽 K, 저쪽 K = Coble 앞자리 상수.
