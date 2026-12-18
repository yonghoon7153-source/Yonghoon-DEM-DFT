# batch 247 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-189)

대상: `panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd` · N-189 (1저자 12-18 업로드 B3b · 파일 이름 'B3.' 이지만 Sakuda B3 와 다른 논문 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 본문 6 쪽 · SI 없음
서지: Sara Panahian Jand, Qian Zhang, Payam Kaghazchi, *Theoretical study of superionic phase transition in Li2S*, *Sci. Rep.* 7, 5873 (2017) · DOI 10.1038/s41598-017-05775-2

DFT 결함 열역학 + AIMD 논문이다 — DEM · MPM · FEM 역학 계산 0 · 압력 0 · 실험 0.  쪽 = 인쇄 쪽 (PDF 1:1).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음 (원자 규모 3D 주기 셀 · 2D → 3D 문제 없음)

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

이 배치에 없음 (압력 0 · 카드가 적은 한계 — 단일 셀 크기 · 궤적 하나 · NVT 부피 고정 · 온도 조절기 미기재 · σ 정규화 규약 — 는 가압 · 탈압과 닿지 않음)

## k — DEM의 한계

이 배치에 없음 (DEM 0)

## l — 소성변형이 왜 어려운가

이 배치에 없음

## m — 받아들일 통찰

- [m] `panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd` | 저온 Li₂S 이온 수송은 이동 장벽보다 운반자 수 (V_Li⁻ 형성 0.80 eV → 열평형 농도 극소) 가 묶는다 — Li₂S 를 복합양극 DEM 에서 '이온 통로 아닌 입자' 로 둘 때의 정성 근거 (수치 σ(300 K) 는 경로 미기재라 쓰지 않음) | p3 · p4 | `txt_p3_vli_080_022_lower` · `txt_p4_transition_900k_300k_sigma`

## n — 논문 에이전트 후보

- [n] H. Moradabadi, P. Kaghazchi, "Thermodynamics and kinetics of defects in Li2S", Appl. Phys. Lett. 108, 213906 (2016) | Li₂S V_Li⁻ 0.27 · Li_i⁺ 0.45 eV NEB 원전 — 우리 `v2/li2s` 의 문헌 짝 후보 (lai2020 ref [27] 과 같은 논문) | 참고 23 | litdb 카드 없음
- [n] Altorfer et al. 1994 (Li₂S 중성자 산란 · 800 K 전이 · D 실험값) | 이 논문의 실험 기준점 | 참고 22 | 카드 없음

## 카드 문제

이 배치에 없음

## 카드 문제

- `lai2020_li2s_interfacial_layer_amorphous_sulfide_cse` (L120 · L362 부근) 와 `comparison_vs_ours.md` §E 'Lai20 Fig. S11 벌크 Li₂S ≈0.45 eV (ref [27] Moradabadi & Kaghazchi APL 2016)' — 이 논문 p3 이 같은 원전을 V_Li⁻ 0.27 · Li_i⁺ 0.45 eV 로 옮겨 적는다 → ≈0.45 는 침입 장벽과 숫자가 같고 빈자리 장벽이 아니다. 남의 카드라 고치지 않음 (새 카드 §7c · §16).
- `liu2024_pband_center_sbo_dual_interface` 도 같은 APL 2016 을 2차로 인용 — 같은 라벨 문제가 있을 수 있음 (확인만 필요).
- 원문 쪽 어긋남 (σ 정규화 규약 · σ(300 K) 경로 미기재 · Frenkel 1.8 eV 규약 · 두 전이 온도 · 중성 V_S 교차 미논의 · 오자 'supersonic') 은 카드 §10 에 적었다. SI 누락 없음.
